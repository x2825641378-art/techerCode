import os

def print_files_os_walk(start_path):
    """
    使用 os.walk 递归打印目录中的文件
    """
    print("使用 os.walk 遍历文件：")
    for root, dirs, files in os.walk(start_path):
        level = root.replace(start_path, '').count(os.sep)
        indent = ' ' * 4 * level
        print(f"{indent}{os.path.basename(root)}/")
        sub_indent = ' ' * 4 * (level + 1)
        for file in files:
            print(f"{sub_indent}{file}")

# 使用当前文件夹
current_directory = os.getcwd()
print_files_os_walk(current_directory)