import subprocess
import sys
from pathlib import Path
from typing import List, Optional
from datetime import datetime
import shutil



#一个字典存储所有脚本的相对路径
SCRIPTS = {
    "bitlockerstatus": "Encryption/Get-BitLockerStatus.ps1",
    "certificatestores": "Encryption/Get-CertificateStores.ps1",
    "lapsoperationallogs": "Encryption/Get-LAPSOperationalLogs.ps1",
    "lapssettings": "Encryption/Get-LAPSSettings.ps1",
    "eventslog": "Log/Get-EventsLog.ps1",
    "firewallrules": "Protect-Update/Get-FirewallRules.ps1",
    "installedpatches": "Protect-Update/Get-InstalledPatches.ps1",
    "updatelog": "Protect-Update/Get-UpdateLog.ps1",
    "windowsdefenderstatus": "Protect-Update/Get-WindowsDefenderStatus.ps1",
    "windowsupdateregistry": "Protect-Update/Get-WindowsUpdateRegistry.ps1",
    "auditpolicy": "System-Audit/Get-AuditPolicy.ps1",
    "gpos": "System-Audit/Get-GPOs.ps1",
    "servicessecurity": "System-Audit/Get-ServicesSecurity.ps1",
    "aclonpath": "Users-Permissions/Get-ACLonPath.ps1",
    "localuseraccounts": "Users-Permissions/Get-LocalUserAccounts.ps1",
    "passwordpolicy": "Users-Permissions/Get-PasswordPolicy.ps1",
    "uacsettings": "Users-Permissions/Get-UACSettings.ps1",
}

# 不需要参数的脚本列表（用于 all 模式）
SCRIPTS_NO_ARGS = [
    "bitlockerstatus",
    "certificatestores",
    "lapsoperationallogs",
    "lapssettings",
    "firewallrules",
    "installedpatches",
    "updatelog",
    "windowsdefenderstatus",
    "windowsupdateregistry",
    "auditpolicy",
    "servicessecurity",
    "localuseraccounts",
    "uacsettings",
]

SCRIPT_BASE_DIR = Path(__file__).parent / "CollectPolicyScript"
POWERSHELL = "powershell"  # 如果用 PowerShell 7，可以改成 "pwsh"

# ===== 输出目录配置 =====
OUTPUT_DIR = Path(__file__).parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)  # 确保输出目录存在

# ===== 2. 调用 PowerShell 脚本 =====
def run_powershell_script(script_path: Path, extra_args: Optional[List[str]] = None) -> str:
    cmd = [
        POWERSHELL,
        "-NoProfile",
        "-ExecutionPolicy", "Bypass",
        "-File", str(script_path),
    ]

    # 添加额外参数
    if extra_args:
        cmd.extend(extra_args)

    try:
        completed = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="gbk",
        )
    except Exception as e:
        print(f"[ERROR] 调用 PowerShell 失败: {e}", file=sys.stderr)
        sys.exit(1)

    if completed.stderr:
        # 只打印一下 stderr，不做复杂处理
        print("=== PowerShell STDERR ===", file=sys.stderr)
        print(completed.stderr, file=sys.stderr)
        print("=========================", file=sys.stderr)

    return completed.stdout

# 对于GPO策略的获取，需要对生成文件进一步处理读取
def ReadGpoContent(script_path: Path, save_html: bool = False):
    
    # 1. 获取当前目录作为输出基准
    base_dir = Path(__file__).parent.resolve()

    gpo_report = base_dir / "GPO_Report.html"
    gpresult_report = base_dir / "GPResult_Report.html"

    # 2. 调用脚本（传入两个绝对路径）
    output = run_powershell_script(
        script_path,
        extra_args=[str(gpo_report), str(gpresult_report)]
    )

    # 3. 读取两个文件内容
    overall_text = ""
    gpresult_text = ""

    if gpo_report.exists():
        with open(str(gpo_report), 'r', encoding="utf-16") as f:
            for _ in range(1000):
                f.readline()  # Skip the first 200 lines
            overall_text = f.read()


    if gpresult_report.exists():
        with open(str(gpresult_report), 'r', encoding="utf-16") as f:
            for _ in range(1250):
                f.readline()  # Skip the first 200 lines
            gpresult_text = f.read()

    # 4. 如果需要保存 HTML 文件，复制到 output 目录
    gpo_html_saved = None
    gpresult_html_saved = None
    if save_html:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if gpo_report.exists():
            gpo_html_saved = OUTPUT_DIR / f"GPO_Report_{timestamp}.html"
            shutil.copy(str(gpo_report), str(gpo_html_saved))
        if gpresult_report.exists():
            gpresult_html_saved = OUTPUT_DIR / f"GPResult_Report_{timestamp}.html"
            shutil.copy(str(gpresult_report), str(gpresult_html_saved))

    # 5. 删除临时文件
    try:
        if gpo_report.exists():
            gpo_report.unlink()
        if gpresult_report.exists():
            gpresult_report.unlink()
    except Exception as e:
        print(f"[WARN] 删除报告文件失败: {e}")

    # 6. 返回给主程序处理
    return {
        "overall": overall_text,
        "gpresult": gpresult_text,
        "raw_output": output,
        "gpo_html_path": gpo_html_saved,
        "gpresult_html_path": gpresult_html_saved,
    }
    


# ===== 3. 解析脚本输出 =====
def parse_output(output_text: str):
    """
    按 ---...--- 分割区域，单独解析一次 RETURN_CODE。

    返回:
      sections: [ {"header": str, "lines": [str, ...]}, ... ]
      return_code: int 或 None
    """
    lines = output_text.splitlines()

    sections = []
    current_header = None
    current_lines = []
    return_code = None

    def flush_section():
        nonlocal current_header, current_lines
        # 没有 header 且没有内容，就不要创建空 section
        if current_header is None and not current_lines:
            return
        header = current_header or ""
        sections.append({
            "header": header,
            "lines": current_lines[:]
        })
        current_header = None
        current_lines = []

    for line in lines:
        stripped = line.strip()

        # 1) 处理 RETURN_CODE，只要解析一次，不加入任何 section
        if stripped.startswith("RETURN_CODE="):
            # 先把当前 section 收尾
            flush_section()
            code_str = stripped.split("=", 1)[1].strip()
            try:
                return_code = int(code_str)
            except ValueError:
                return_code = None
            # 不把这行加入 current_lines
            continue

        # 2) 处理 ---xxx--- 分隔行：开启一个新的 section
        if stripped.startswith("---") and stripped.endswith("---") and len(stripped) >= 6:
            flush_section()
            inner = stripped.strip("-").strip()
            current_header = inner  # 这里存 header 文本
            current_lines = []
            continue

        # 3) 普通内容行，直接加入当前 section 内容
        current_lines.append(line)

    # 处理最后一个 section
    flush_section()

    return sections, return_code


def save_to_file(script_name: str, output: str, suffix: str = ""):
    """
    将采集结果原封不动保存到文件中。
    
    参数:
        script_name: 脚本名称（如 'bitlockerstatus'）
        output: 原始输出内容
        suffix: 可选后缀（如 '_Application'）
    
    返回:
        保存的文件路径
    """
    # 生成带时间戳的文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{script_name}{suffix}_{timestamp}.txt"
    filepath = OUTPUT_DIR / filename
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(output)
    
    return filepath


def run_single_script(script_name: str, extra_args: Optional[List[str]] = None, save_html: bool = False):
    """
    运行单个脚本并返回结果。
    
    参数:
        script_name: 脚本名称
        extra_args: 额外参数
        save_html: 是否保存 GPO 的 HTML 文件
    
    返回:
        (output, return_code, extra_info)
    """
    script_path = SCRIPT_BASE_DIR / SCRIPTS[script_name]
    
    if not script_path.exists():
        print(f"[ERROR] 找不到脚本: {script_path}")
        return None, None, None
    
    extra_info = {}
    
    if script_name == "gpos":
        raw_result = ReadGpoContent(script_path, save_html=save_html)
        output = raw_result["raw_output"]
        extra_info = raw_result
    else:
        output = run_powershell_script(script_path, extra_args)
    
    sections, return_code = parse_output(output)
    
    return output, return_code, extra_info


def run_all_policies():
    """
    运行所有策略采集脚本并保存结果。
    """
    print("=" * 60)
    print("开始采集所有策略...")
    print("=" * 60)
    
    success_count = 0
    fail_count = 0
    results = []
    
    # 1. 运行不需要参数的脚本
    for script_name in SCRIPTS_NO_ARGS:
        print(f"\n>>> 正在采集: {script_name}")
        output, return_code, _ = run_single_script(script_name)
        
        if return_code == 0:
            saved_path = save_to_file(script_name, output)
            print(f"    [成功] 已保存到: {saved_path}")
            success_count += 1
            results.append((script_name, "成功", str(saved_path)))
        else:
            print(f"    [失败] 返回码: {return_code}")
            fail_count += 1
            results.append((script_name, "失败", f"返回码={return_code}"))
    
    # 2. 运行 eventslog（三种日志类型）
    log_types = ["Application", "System", "Security"]
    for log_type in log_types:
        script_name = "eventslog"
        print(f"\n>>> 正在采集: {script_name} ({log_type})")
        output, return_code, _ = run_single_script(script_name, extra_args=[log_type, "50"])
        
        if return_code == 0:
            saved_path = save_to_file(script_name, output, suffix=f"_{log_type}")
            print(f"    [成功] 已保存到: {saved_path}")
            success_count += 1
            results.append((f"{script_name}_{log_type}", "成功", str(saved_path)))
        else:
            print(f"    [失败] 返回码: {return_code}")
            fail_count += 1
            results.append((f"{script_name}_{log_type}", "失败", f"返回码={return_code}"))
    
    # 3. 运行 passwordpolicy（Local 和 Domain）
    policy_scopes = ["Local", "Domain"]
    for scope in policy_scopes:
        script_name = "passwordpolicy"
        print(f"\n>>> 正在采集: {script_name} ({scope})")
        output, return_code, _ = run_single_script(script_name, extra_args=[scope])
        
        if return_code == 0:
            saved_path = save_to_file(script_name, output, suffix=f"_{scope}")
            print(f"    [成功] 已保存到: {saved_path}")
            success_count += 1
            results.append((f"{script_name}_{scope}", "成功", str(saved_path)))
        else:
            print(f"    [失败] 返回码: {return_code}")
            fail_count += 1
            results.append((f"{script_name}_{scope}", "失败", f"返回码={return_code}"))
    
    # 4. 运行 gpos（保存 HTML 文件）
    script_name = "gpos"
    print(f"\n>>> 正在采集: {script_name}")
    output, return_code, extra_info = run_single_script(script_name, save_html=True)
    
    if return_code == 0:
        saved_path = save_to_file(script_name, output)
        print(f"    [成功] 已保存到: {saved_path}")
        if extra_info.get("gpo_html_path"):
            print(f"    [成功] GPO HTML 已保存到: {extra_info['gpo_html_path']}")
        if extra_info.get("gpresult_html_path"):
            print(f"    [成功] GPResult HTML 已保存到: {extra_info['gpresult_html_path']}")
        success_count += 1
        results.append((script_name, "成功", str(saved_path)))
    else:
        print(f"    [失败] 返回码: {return_code}")
        fail_count += 1
        results.append((script_name, "失败", f"返回码={return_code}"))
    
    # 5. 输出汇总
    print("\n" + "=" * 60)
    print("采集完成汇总")
    print("=" * 60)
    print(f"成功: {success_count} 项")
    print(f"失败: {fail_count} 项")
    print("\n详细结果:")
    for name, status, detail in results:
        print(f"  - {name}: {status} ({detail})")


def main():
    # 参数验证
    if len(sys.argv) < 2:
        print("用法: python main.py <脚本名称|all> [额外参数...]")
        print("可用脚本:")
        for name in SCRIPTS.keys():
            print(f"  - {name}")
        print("  - all (采集所有策略)")
        sys.exit(3)
    
    # all 模式：采集所有策略
    if sys.argv[1].lower() == "all":
        run_all_policies()
        return
    
    # 单个脚本模式
    if SCRIPTS.get(sys.argv[1], 0) == 0:
        print("argv invalid")
        sys.exit(4)
    
    script_name = sys.argv[1]
    script_extra_args = sys.argv[2:] if len(sys.argv) > 2 else None
    
    # 运行脚本
    output, return_code, extra_info = run_single_script(script_name, extra_args=script_extra_args)
    
    if output is None:
        sys.exit(1)
    
    # 对于 gpos，输出额外内容
    if script_name == "gpos" and extra_info:
        print(extra_info.get("overall", ""))
        print(extra_info.get("gpresult", ""))
    
    # 解析输出
    sections, _ = parse_output(output)

    # 输出各个 section 内容
    print("===== 分割后的内容 =====")
    for i, sec in enumerate(sections, start=1):
        print(f"\n--- Section {i} ---")
        header = sec["header"] or "无"
        print(f"[HEADER] {header}")
        print("[CONTENT]")
        for ln in sec["lines"]:
            print(ln)

    # 最后单独输出一次 RETURN_CODE
    print("\n===== RETURN_CODE =====")
    print(return_code)

    # 如果返回码为0，保存结果到文件
    if return_code == 0:
        saved_path = save_to_file(script_name, output)
        print("\n===== 结果已保存 =====")
        print(f"文件路径: {saved_path}")


if __name__ == "__main__":
    main()