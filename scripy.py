import os
import sys
import ctypes
import subprocess
import re
import time


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    params = " ".join([f'"{x}"' for x in sys.argv])
    ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)

def get_jvms_list():
    try:
        result = subprocess.run(["jvms", "list"], capture_output=True, text=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print("jvms 未找到或未安装。")
        return
    lines = result.stdout.splitlines()
    versions = []
    for line in lines:
        line = line.strip()
        if line.startswith("Installed") or line == "":
            continue
        import re
        m = re.match(r"^\*?\s*(\d+)\)\s*(.+)$", line)
        if m:
            index = m.group(1)
            version = m.group(2).strip()
            versions.append((index, version))
    return versions

def choose_version(versions):
    print("请选择 Java 版本:")
    print("------------------------------------------------------------------------------------------")
    for i, (_, v) in enumerate(versions, 1):
        print(f"{i}. {v}")
    while True:
        choice = input(f"输入数字 (1-{len(versions)}): ").strip()
        if choice.isdigit():
            choice_int = int(choice)
            if 1 <= choice_int <= len(versions):
                return versions[choice_int - 1]
        print("输入无效，请重新输入。")

def switch_java(index):
    print("------------------------------------------------------------------------------------------")
    print(f"正在执行：jvms switch {index}")
    ret = subprocess.call(["jvms", "switch", index])
    if ret != 0:
        print("切换失败！请检查 jvms 是否正确安装。")
        sys.exit(1)

def modify_maven_settings(version, settings_path, base_repo_dir):

    repo_path = base_repo_dir+"/"+version
    print("------------------------------------------------------------------------------------------")
    print(f"正在修改 Maven 本地仓库为: {repo_path}")
    with open(settings_path, "r", encoding="utf-8") as f:
        content = f.read()
    pattern = r'(<(?:\w+:)?localRepository>).*?(</(?:\w+:)?localRepository>)'

    new_content = re.sub(pattern, r'\1' + repo_path + r'\2', content, flags=re.DOTALL)

    with open(settings_path, "w", encoding="utf-8") as f:
        f.write(new_content)
    print("修改完成！")

def check_java_version():
    print("------------------------------------------------------------------------------------------")
    print("切换后当前 java 版本:")
    subprocess.call(["java", "-version"])

def main():
    if not is_admin():
        print("当前脚本未以管理员身份运行，尝试请求管理员权限...")
        run_as_admin()
        sys.exit(0)

    # 这里改成你自己的路径
    MAVEN_SETTINGS = r"D:/Program Files/Maven/conf/settings.xml"
    BASE_REPO_DIR = r"D:/Program Files/Maven/repository"

    versions = get_jvms_list()
    if not versions:
        print("未找到任何 jvms 安装的 Java 版本，请先安装。")
        return

    index, version = choose_version(versions)
    switch_java(index)
    check_java_version()
    modify_maven_settings(version, MAVEN_SETTINGS, BASE_REPO_DIR)



if __name__ == "__main__":
    main()
    os.system('pause')
