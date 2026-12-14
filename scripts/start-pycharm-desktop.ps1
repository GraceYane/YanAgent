<# 通过已打开的 PyCharm 项目启动后端，再启动连接外部后端的桌面。 #>
param(
    [ValidateSet('Run', 'Debug')][string]$Mode = 'Debug',
    [switch]$Check
)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
$projectRoot = Split-Path $PSScriptRoot -Parent
$desktopRoot = Join-Path $projectRoot 'desktop'
$configName = 'YanAgent Backend Debug'

function Write-LaunchLog([string]$Message) {
    # 输出带文件与流程位置的中文启动日志。
    Write-Host "[start-pycharm-desktop.ps1][启动] $Message"
}

function Test-BackendPort([int]$Port) {
    # 只探测本机 TCP 监听，断点暂停 HTTP 线程也不会误判为端口空闲。
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $task = $client.ConnectAsync('127.0.0.1', $Port)
        return ($task.Wait(300) -and $client.Connected)
    } catch {
        return $false
    } finally {
        $client.Dispose()
    }
}

try {
    foreach ($command in @('node.exe', 'npm.cmd')) {
        if (-not (Get-Command $command -ErrorAction SilentlyContinue)) {
            throw "未找到 $command，请安装 Node.js 后重新打开脚本。"
        }
    }
    foreach ($dependency in @('electron/package.json', 'vite/bin/vite.js')) {
        if (-not (Test-Path (Join-Path $desktopRoot "node_modules/$dependency"))) {
            throw "桌面依赖不完整，请先在 $desktopRoot 运行 npm install。"
        }
    }
    $portText = $env:YANAGENT_EXTERNAL_BACKEND_PORT
    if ([string]::IsNullOrWhiteSpace($portText)) { $portText = '9876' }
    $port = 0
    if ($portText.Trim() -notmatch '^\d+$' -or
        -not [int]::TryParse($portText.Trim(), [ref]$port) -or $port -lt 1 -or $port -gt 65535) {
        throw 'YANAGENT_EXTERNAL_BACKEND_PORT 必须为 1～65535 的整数。'
    }
    $env:YANAGENT_EXTERNAL_BACKEND_PORT = [string]$port

    # 只读 IDE 配置；不修改用户的运行配置或调试器设置。
    $workspaceFile = Join-Path $projectRoot '.idea/workspace.xml'
    if (-not (Test-Path $workspaceFile)) {
        throw "请先在 PyCharm 打开 $projectRoot，并选择 $configName 配置。"
    }
    [xml]$workspace = Get-Content -LiteralPath $workspaceFile -Raw -Encoding UTF8
    $manager = $workspace.project.component | Where-Object { $_.name -eq 'RunManager' }
    $configuration = @($manager.configuration | Where-Object { $_.name -eq $configName })
    if ($configuration.Count -ne 1 -or $manager.selected -ne "Python.$configName") {
        throw "已保存的运行配置不匹配，请在 PyCharm 顶部选择 $configName 并保存设置后重试。"
    }
    $scriptOption = $configuration[0].option | Where-Object { $_.name -eq 'SCRIPT_NAME' }
    $backendScript = [IO.Path]::GetFullPath($scriptOption.value.Replace('$PROJECT_DIR$', $projectRoot))
    if ($backendScript -ine (Join-Path $projectRoot 'app.py')) {
        throw "$configName 的脚本不是当前项目 app.py，请检查 PyCharm 配置。"
    }
    Write-LaunchLog "配置检查通过：$configName；模式=$Mode；端口=$port。"
    if (-not $Check -and (Test-BackendPort $port)) {
        throw "端口 $port 已在监听。请先在 PyCharm 停止原后端，再启动或切换 Run/Debug，避免重复进程。"
    }

    # 按进程和项目窗口双重定位；同一个 PyCharm 进程可能打开多个项目。
    Add-Type -TypeDefinition @'
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
// 只负责定位与激活指定项目窗口，不结束进程或修改 IDE 配置。
public static class YanAgentIdeWindow {
    // 接收每一个顶层窗口的枚举回调。
    private delegate bool WindowCallback(IntPtr handle, IntPtr data);
    // 枚举桌面上的顶层窗口。
    [DllImport("user32.dll")] private static extern bool EnumWindows(WindowCallback callback, IntPtr data);
    // 判断窗口是否可见。
    [DllImport("user32.dll")] private static extern bool IsWindowVisible(IntPtr handle);
    // 读取项目窗口标题。
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] private static extern int GetWindowText(IntPtr handle, StringBuilder text, int count);
    // 读取窗口所属进程，用于排除 Electron 及其他应用。
    [DllImport("user32.dll")] private static extern uint GetWindowThreadProcessId(IntPtr handle, out uint process);
    // 判断窗口是否已最小化。
    [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr handle);
    // 只在最小化时恢复窗口，保留其他窗口布局。
    [DllImport("user32.dll")] public static extern bool ShowWindowAsync(IntPtr handle, int command);
    // 请求将指定项目窗口切到前台。
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr handle);
    // 检查实际前台窗口，避免向其他应用发送快捷键。
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    // 枚举 PyCharm 的 YanAgent 主窗口，排除其他项目及同名 Electron 桌面。
    public static IntPtr[] Find(uint[] processes) {
        var matches = new List<IntPtr>();
        EnumWindows(delegate(IntPtr handle, IntPtr data) {
            uint process;
            GetWindowThreadProcessId(handle, out process);
            if (!IsWindowVisible(handle) || Array.IndexOf(processes, process) < 0) return true;
            var title = new StringBuilder(1024);
            GetWindowText(handle, title, title.Capacity);
            var name = title.ToString();
            if (name.StartsWith("YanAgent – ", StringComparison.OrdinalIgnoreCase) ||
                name.StartsWith("YanAgent — ", StringComparison.OrdinalIgnoreCase) ||
                name.StartsWith("YanAgent - ", StringComparison.OrdinalIgnoreCase)) matches.Add(handle);
            return true;
        }, IntPtr.Zero);
        return matches.ToArray();
    }
}
'@
    $ideProcesses = @(Get-Process -Name pycharm64, pycharm -ErrorAction SilentlyContinue)
    # Windows PowerShell 5.1 不识别 uint 简写，显式使用 .NET 无符号整数数组。
    $windows = @([YanAgentIdeWindow]::Find([System.UInt32[]]@($ideProcesses | ForEach-Object { $_.Id })))
    if ($windows.Count -ne 1) {
        throw "找到 $($windows.Count) 个 YanAgent PyCharm 项目窗口。请保持一个 YanAgent 项目窗口打开后重试。"
    }
    Write-LaunchLog '已找到唯一的 YanAgent PyCharm 项目窗口。'
    if ($Check) {
        Write-LaunchLog '仅检查：已验证窗口定位，不激活窗口、不发送快捷键或启动后端、桌面。'
        & node.exe (Join-Path $PSScriptRoot 'debug-desktop-check.mjs')
        exit $LASTEXITCODE
    }
    $ideHandle = $windows[0]
    if ([YanAgentIdeWindow]::IsIconic($ideHandle)) {
        [void][YanAgentIdeWindow]::ShowWindowAsync($ideHandle, 9)
    }
    [void][YanAgentIdeWindow]::SetForegroundWindow($ideHandle)
    Start-Sleep -Milliseconds 500
    if ([YanAgentIdeWindow]::GetForegroundWindow() -ne $ideHandle) {
        throw '无法激活 PyCharm 项目窗口；请关闭遮挡对话框，保持 PyCharm 与脚本使用相同权限后重试。'
    }
    Add-Type -AssemblyName System.Windows.Forms
    $shortcut = if ($Mode -eq 'Debug') { '+{F9}' } else { '+{F10}' }
    Write-LaunchLog "向 YanAgent 项目发送 $Mode 快捷键，请暂时不要切换窗口。"
    if ([YanAgentIdeWindow]::GetForegroundWindow() -ne $ideHandle) {
        throw '前台窗口已变化，已取消发送快捷键，请重新双击脚本。'
    }
    [System.Windows.Forms.SendKeys]::SendWait($shortcut)

    # 这是启动提示等待；Debug 超时不会杀进程、重启或关闭调试器。
    Write-LaunchLog '已发送启动快捷键，正在等待后端监听（最多约 20 秒）。'
    $waitUntil = [DateTime]::UtcNow.AddSeconds(20)
    while (-not (Test-BackendPort $port) -and [DateTime]::UtcNow -lt $waitUntil) {
        Start-Sleep -Milliseconds 500
    }
    if (Test-BackendPort $port) {
        & node.exe (Join-Path $PSScriptRoot 'debug-desktop-check.mjs')
        $healthResult = $LASTEXITCODE
        if ($healthResult -eq 2 -or $healthResult -eq 3) { throw '后端健康响应不匹配，请检查 PyCharm 输出。' }
        if ($healthResult -ne 0 -and $Mode -eq 'Run') { throw '普通运行后端未正常响应，请检查 PyCharm 输出。' }
    } elseif ($Mode -eq 'Run') {
        throw '后端未开始监听，请检查 PyCharm Run 输出及快捷键设置（Shift+F10）。'
    } else {
        Write-LaunchLog '后端尚未监听，可能停在启动断点。继续启动桌面，请到 PyCharm 查看或继续执行。'
    }

    # 已有此项目的 Electron 时复用它，避免双击脚本打开多个桌面。
    $electronPath = [IO.Path]::GetFullPath((Join-Path $desktopRoot 'node_modules/electron/dist/electron.exe'))
    $electron = @(Get-CimInstance Win32_Process -Filter "Name='electron.exe'" |
        Where-Object { $_.ExecutablePath -ieq $electronPath })
    if ($electron.Count -gt 0) {
        Write-LaunchLog '此项目的 Electron 已在运行，沿用现有桌面窗口。'
        exit 0
    }
    Push-Location $desktopRoot
    try {
        Write-LaunchLog '正在构建并启动桌面（npm run dev:external），请保留日志窗口。'
        & npm.cmd run dev:external
        $desktopResult = $LASTEXITCODE
    } finally {
        Pop-Location
    }
    if ($desktopResult -ne 0) { throw "桌面构建或启动失败，退出码=$desktopResult，请查看上方日志。" }
    exit 0
} catch {
    Write-Host "[start-pycharm-desktop.ps1][启动失败] $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
