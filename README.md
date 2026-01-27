# <center>脚本集说明文档</center>
## 1、分类建模
### 详见pdf文件

## 2、脚本集

1. **Get-ACLonPath.ps1**
	
	功能描述：检查指定文件或路径的 ACL（DACL/SACL），输出 icacls 与 Get-Acl 审计信息，便于权限与审计配置审查。

	收集目的：评估对象访问控制是否满足最小权限，识别过宽权限与审计配置缺口。

	调用方法：`.\Get-ACLonPath.ps1 -Path <filename|path>`

    参数说明：
    
	+ filename|path定义了将要读取ACL的文件夹或者文件
***

2. **Get-AuditPolicy.ps1**

	功能描述：获取系统审计策略（使用 auditpol），列出各审计类别与子项的当前配置，便于取证与合规检查。

	收集目的：判断审计覆盖面是否满足合规/取证要求，发现未启用的关键审计项。

	调用方法：`.\Get-AuditPolicy.ps1`

***


3. **Get-BitLockerStatus.ps1**

	功能描述：查询 BitLocker 卷的加密与保护状态（优先使用 Get-BitLockerVolume，失败时回退到 manage-bde 输出）。

	收集目的：确认数据盘加密与保护器配置，评估数据泄露风险与合规性。

	调用方法：`.\Get-BitLockerStatus.ps1 [A-Z:]`

    参数说明：
    
	+ A-Z:定义了将要查询bitlocker状态的盘符。

| 安全参数           |     参数说明     |安全基线           | 
|-------------------|------------------|------------------|
| ProtectionStatus   | 保护状态|安全 true  -- 危险 false             |
| VolumeStatus       | 卷状态|安全 FullyEncrypted-- 危险 FullyDecrypted |


***


1. **Get-CertificateStores.ps1**

	功能描述：列出本地计算机证书存储（例如 Root/CA/TrustedPeople），显示主题、指纹与到期时间，便于信任链核查。

	收集目的：审核受信任证书/根证书，发现可疑或过期证书，降低中间人攻击与信任链风险。

	调用方法：`.\Get-CertificateStores.ps1`

***


5. **Get-EventsLog.ps1**

	功能描述：导出指定事件日志（Application/System/Security 等）的最新若干条记录，便于快速审阅近期事件。

	收集目的：回溯关键系统/安全事件，为问题定位、取证与异常分析提供证据链。

	调用方法：`.\Get-EventsLog.ps1 <LogName> <Count>`

    参数说明：
    
	+ LogName定义了将要收集的日志的分类。
    
	+ Count定义了将要收集日志的件数。

***


6. **Get-FirewallRules.ps1**

	功能描述：列出本机防火墙规则（优先使用 PowerShell NetSecurity 模块，失败时回退到 netsh 输出）。

	收集目的：盘点入/出站策略，识别过度放行或异常规则，评估边界防护有效性与暴露面。

	调用方法：`.\Get-FirewallRules.ps1`

***


7. **Get-GPOs.ps1**

	功能描述：列出域/本地的 GPO，并可生成 HTML 报告（Get-GPO/Get-GPOReport，或使用 gpresult 回退）。

	收集目的：清点生效及链接策略、输出差异，支撑基线核对、变更审计与合规检查。

	调用方法：`.\Get-GPOs.ps1 [-GpoReportPath <path>] [-GpResultHtmlPath <path>]`

    参数说明：
    
	+ -GpoReportPath path定义了生成gporeport文件的路径。
    
	+ -GpResultHtmlPath path定义了生成GpResult文件的路径。
    
	***补充：该脚本路径需要是绝对路径。***

***


8. **Get-InstalledPatches.ps1**

	功能描述：列出已安装补丁（优先 Get-HotFix，失败时用 DISM 或 WMIC 回退）。

	收集目的：核查补丁合规与缺口，评估已知漏洞暴露面与修复及时性。

	调用方法：`.\Get-InstalledPatches.ps1`

***


9. **Get-LAPSSettings.ps1**

	功能描述：读取 Windows LAPS / AdmPwd 的相关注册表策略键，检查 LAPS 是否配置，同时使用wevtutil来查询相关日志。

	收集目的：确认本地管理员口令轮换是否启用及策略强度，降低口令复用与横向移动风险。

	调用方法：`.\Get-LAPSSettings.ps1`

***


10. **Get-LocalUserAccounts.ps1**

	功能描述：获取本地用户账号详情（优先 Get-LocalUser，失败时回退到 net user / ADSI）。

	收集目的：发现异常或高风险本地账户（禁用、过期、空口令等），辅助最小化账户面。

	调用方法：`.\Get-LocalUserAccounts.ps1`

***


11. **Get-PasswordPolicy.ps1**

	功能描述：获取密码策略（Domain 或 Local 范围），包含 net accounts、secedit 导出等信息。

	收集目的：校验密码复杂度/历史/锁定等参数是否满足基线与合规要求，包括一部分登入安全策略。

	调用方法：`.\Get-PasswordPolicy.ps1 -Scope <Domain|Local>`

    参数说明：
    
	+ -Scope定义了你将要收集本地密码策略还是域密码策略。

| 安全参数           |     参数说明     |安全基线           | 
|-------------------|------------------|------------------|
| LockoutBadCount   | 锁定阈值|安全 5~10  -- 危险 0 |
| RestrictAnonymous   | 匿名 SID 枚举允许|安全 0  -- 危险 1 |
| RestrictAnonymousSAM   |禁止匿名枚举 SAM|安全 1  -- 危险 0 |
| LimitBlankPasswordUse   |禁止空密码远程登录|安全 1  -- 危险 0 |
| EnableSecuritySignature   |启用签名|安全 1  -- 危险 0 |
| NoLMHash   |不允许保存弱 LM Hash|安全 1  -- 危险 0 |
| 密码长度最小值   ||安全 >=10  -- 危险 <10 |
| 密码复杂度   |要求大小写/数字/特殊字符|安全 1  -- 危险 0 |
| 密码最长使用期限   ||安全 <=30  -- 危险 >45 |
| 密码历史   ||安全 >=24  -- 危险 <10 |



***


1.  **Get-ServicesSecurity.ps1**

	功能描述：列出系统服务及其配置/状态（使用 Win32_Service / Get-CimInstance）。

	收集目的：识别高权限或异常启动类型服务，评估持久化手段与横向移动潜在风险。

	调用方法：`.\Get-ServicesSecurity.ps1`

***


13. **Get-UACSettings.ps1**

	功能描述：读取 UAC / Policies\System 下的常用设置项（如 EnableLUA、ConsentPromptBehavior* 等）。

	收集目的：判断提权交互与安全阈值是否被弱化，降低绕过 UAC 的风险。

	调用方法：`.\Get-UACSettings.ps1`

| 安全参数           |     参数说明     |安全基线           | 
|-------------------|------------------|------------------|
| EnableLUA   | UAC总开关|安全 1  -- 危险 0 |
| ConsentPromptBehaviorAdmin   | 管理员提升提示级别|安全 2,3,5  -- 危险 0 |
| PromptOnSecureDesktop   | 安全桌面|安全 1 -- 危险 0 |
| ConsentPromptBehaviorUser   | 标准用户提权行为|安全 3  |
| EnableSecureUIAPaths   | 保护 UI 自动化路径|安全 1 -- 危险 0  |
| EnableUIADesktopToggle   | 是否允许用户在 UI Access 程序之间切换桌面。|安全 0 -- 危险 1  |
***


14. **Get-UpdateLog.ps1**

	功能描述：导出/生成 Windows Update 日志（调用 Get-WindowsUpdateLog 并保存到指定路径）。

	收集目的：支持对更新失败/补丁安装问题的溯源与排障，定位失败阶段与原因。

	调用方法：`.\Get-UpdateLog.ps1 [<path\filename>]`

    参数说明：
    
	+ path\filename 定义了Get-WindowsUpdateLog命令输出文件的所在路径。

***


15. **Get-WindowsDefenderStatus.ps1**

	功能描述：收集 Windows Defender 状态与偏好设置（Get-MpComputerStatus / Get-MpPreference / 注册表读取）。

	收集目的：审核防护引擎状态、签名、排除项与策略偏好，确认防护有效性与潜在误配。

	调用方法：`.\Get-WindowsDefenderStatus.ps1`


| 安全参数           |     参数说明     |安全基线           | 
|-------------------|------------------|------------------|
| RealTimeProtectionEnabled   | 实时防护|安全 true  -- 危险 false |
| OnAccessProtectionEnabled   | 访问扫描|安全 true  -- 危险 false |
| BehaviorMonitorEnabled   | 行为监控|安全 true  -- 危险 false |
| IoavProtectionEnabled   | 下载/文件来源扫描|安全 true  -- 危险 false |
| NISEnabled   | 网络入侵防护|安全 true  -- 危险 false |
| EnableNetworkProtection   | 网络保护|安全 1  -- 危险 0 |
| ControlledFolderAccess  | 受控文件夹访问|安全 1  -- 危险 0 |
| AntivirusEnabled  | Windows Defender 服务|安全 true  -- 危险 false |

***


1.  **Get-WindowsUpdateRegistry.ps1**

	功能描述：读取与 Windows Update / AU 相关的注册表路径并可输出，便于自动化分析。

	收集目的：核对更新通道、延期与强制策略等关键项，评估补丁及时性与策略一致性。

	调用方法：`.\Get-WindowsUpdateRegistry.ps1`

| 安全参数           |     参数说明     |安全基线           | 
|-------------------|------------------|------------------|
| NoAutoUpdate   | 关闭自动更新|安全 0  -- 危险 1 |
| NNoAUShutdownOption   | 禁止关机时安装更新|安全 0  -- 危险 1 |

***


17. **Get-LAPSOperationalLogs.ps1**

	功能描述：读取 Windows LAPS 操作事件日志通道（Microsoft-Windows-LAPS/Operational），按时间倒序获取最近指定条数并以文本格式输出。

	收集目的：审计与排查 LAPS 部署/口令轮换/检索等事件，定位失败原因并验证策略生效情况。

	调用方法：`.\Get-LAPSOperationalLogs.ps1 [-Count <n>]`

    参数说明：
    
	+ -Count 定义了读取的最新日志条数，默认 50（倒序）。

***

## 3、Python主程序说明 (main.py)
`main.py` 是本工具集的中央控制程序，负责统一调度、执行 PowerShell 采集脚本，并规范化处理输出结果。

### 3.1 功能与作用
1.  **统一入口**：通过统一的命令行接口调用不同类别的安全采集脚本，无需手动切换目录寻找 PowerShell 脚本。
2.  **批量采集**：支持 `all` 模式，一键运行所有预设的无参数策略脚本以及关键日志、密码策略等，适合全面审计场景。
3.  **结果保存**：自动将脚本的运行结果保存到 `output/` 目录，文件名包含脚本标识和时间戳，防止覆盖。
4.  **编码处理**：处理 PowerShell 在中文 Windows 环境下的 GBK 编码输出，并统一保存为 UTF-8 格式，便于后续分析。
5.  **格式解析**：解析脚本输出中的特定标记（如 `RETURN_CODE`、段落分隔符），判断执行状态。

### 3.2 输入与输出
*   **输入**：
    *   **脚本缩写**：指定要运行的脚本（如 `bitlockerstatus`）或使用 `all` 进行批量采集。
    *   **额外参数**：部分脚本需要的参数（如日志类型、读取条数、策略范围等）。
*   **输出**：
    *   **控制台**：实时显示执行过程、解析后的分段内容、错误信息及最终返回码。
    *   **文件**：在 `output/` 目录下生成带时间戳的 `.txt` 结果文件；对于 GPO 采集，还会额外保存 HTML 格式报告。

### 3.3 内部函数调用流程
主程序执行流程如下：
1.  **`main()`**：入口函数，解析命令行参数，判断是单脚本模式还是 `all` 模式。
2.  **`run_all_policies()`**：若为 `all` 模式，依次遍历预定义的脚本列表，循环调用 `run_single_script()`，并在最后输出汇总报告。
3.  **`run_single_script()`**：
    *   根据缩写查找对应的 PowerShell 脚本路径。
    *   如果是 GPO 脚本，调用 `ReadGpoContent()` 特殊处理（文件读取与移动）。
    *   否则调用 `run_powershell_script()` 执行脚本。
4.  **`run_powershell_script()`**：通过 `subprocess` 调用 PowerShell 进程，捕获 stdout/stderr，并进行 GBK 解码。
5.  **`parse_output()`**：处理脚本回显，解析 `RETURN_CODE` 及 `---Header---` 分段标记。
6.  **`save_to_file()`**：如果脚本执行成功（RETURN_CODE=0），将结果以 UTF-8 格式保存至本地文件。

<div align="center">
  <img src="img/程序流程图.png" alt="程序流程图" />
</div>

### 3.4 脚本调用方法与缩写对照
调用命令格式：`python main.py <function> [argv]`

**示例**：
*   **采集全部**：`python main.py all`
*   **采集特定项**：`python main.py firewallrules`
*   **带参数采集**：`python main.py eventslog System 50`

下表列出了所有可用的 function 缩写（填入 function 处）：

| 缩写              | 脚本说明                                      | 是否需要传入参数 |
|-------------------|-----------------------------------------------|------------------|
| bitlockerstatus   | 查询 BitLocker 卷的加密与保护状态             | 是               |
| certificatestores | 列出本地计算机证书存储                       | 否               |
| lapsoperationallogs | 读取 LAPS 操作事件日志                      | 否               |
| lapssettings      | 检查 LAPS 配置与相关日志                     | 否               |
| eventslog         | 导出指定事件日志的最新若干条记录             | 是               |
| firewallrules     | 列出本机防火墙规则                           | 否               |
| installedpatches  | 列出已安装补丁                               | 否               |
| updatelog         | 导出/生成 Windows Update 日志                | 是               |
| windowsdefenderstatus | 收集 Windows Defender 状态与偏好设置      | 否               |
| windowsupdateregistry | 读取与 Windows Update 相关的注册表路径    | 否               |
| auditpolicy       | 获取系统审计策略                             | 否               |
| gpos              | 列出域/本地的 GPO 并生成 HTML 报告           | 否 **(主程序自动读取)**|
| servicessecurity  | 列出系统服务及其配置/状态                    | 否               |
| aclonpath         | 检查指定文件或路径的 ACL                     | 是               |
| localuseraccounts | 获取本地用户账号详情                         | 否               |
| passwordpolicy    | 获取密码策略                                 | 是               |
| uacsettings       | 读取 UAC 的常用设置项                        | 否               |


