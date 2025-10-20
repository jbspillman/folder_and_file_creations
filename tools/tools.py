import pandas as pd
import subprocess
import datetime
import logging
import random
import string
import shutil
import time
import json
import os

target_free_percent = 49


def the_logger():
    # Configure the logger
    logging.basicConfig(
        level=logging.INFO,  # Set the desired logging level
        format='%(asctime)s | %(levelname)s | %(lineno)d | %(funcName)s() | %(message)s'
    )
    # Create a logger instance
    logger = logging.getLogger(__name__)
    return logger


def read_excel_data_tests(xlsx_file_path):
    logger.info(f'Reading supplied excel file : {xlsx_file_path}')
    df = pd.read_excel(xlsx_file_path)
    json_data = df.to_json(orient='records', indent=4)
    xlsx_to_json_file = f'{xlsx_file_path}.json'

    with open(xlsx_to_json_file, 'w') as f:
        f.write(json_data)
    with open(xlsx_to_json_file, 'r') as file:
        json_data = json.load(file)

    json_string = json.dumps(json_data, indent=4)
    with open(xlsx_to_json_file, 'w') as f:
        f.write(json_string)

    return json_data


def unix_disk_space_checker(logger, path):
    """ Check the path for free space using os commands """
    logger.debug(f'running : unix_disk_space_checker @ {path}')
    # Filesystem 0
    # Size       1
    # Used       2
    # Avail      3
    # Use%       4
    # Mounted on 5
    command = f'df -h {path} | grep {path}'
    
    run_clean = False
    result = subprocess.run(command, shell=True, capture_output=True, text=True, check=True)
    used_pct = 0
    x = 0
    for line in result.stdout.split(' '):
        line = line.rstrip()
        if line:
            x += 1
            if x == 5:
                used_pct = int(line.replace('%', ''))
                if used_pct > target_free_percent:
                    logger.warning(f"{path} is at {line} Used!")
                    run_clean = True
                    break
                else:
                    logger.info(f"{path} is at {line} Used!")
                    run_clean = False
                    break
                    
    return run_clean
    # clean_drive_space(logger, path, used_pct)

        
 

def clean_drive_space(logger, path):
    logger.debug(f'running : clean_drive_space @ {path}')
    keep_cleaning = True
    
    z = 0
    while keep_cleaning:
        list_path = os.listdir(path)
        for fldr_file in list_path:
            z += 1
            tgt_sub_path = os.path.join(path, fldr_file)
            if '0' in str(z):
                logger.info(f'SUB_FOLDER_PATH TO BE REMOVED [{z}]: {tgt_sub_path}')
            
            remove_directory_recursively(logger, tgt_sub_path)
            keep_cleaning = unix_disk_space_checker(logger, path)
            if not keep_cleaning:
                return
    

 
def windows_disk_space_checker(logger, path):
    """ Check the path for free space using os commands """
    return False


def remove_directory_recursively(logger, path):
    """Removes a directory and its contents recursively.
    Args:
        logger: the logging created.
        path: The path to the directory to remove.
    """
    if os.path.exists(path):       
        try:
            shutil.rmtree(path)
            logger.debug(f"Successfully removed directory: {path}")
            time.sleep(1)
        except FileNotFoundError:
            logger.warning(f"Directory not found: {path}")
            time.sleep(1)
        except OSError as e:
            logger.warning(f"Error removing directory {path}  {e}")
            time.sleep(1)


def random_filename(format_type):
    name = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
    ext_map = {
        "json": ".json",
        "markdown": ".md",
        "code": ".py",
        "plain": ".txt"
    }
    return name + ext_map.get(format_type, ".txt")


def generate_json_content(target_size):
    obj = {}
    max_keys = 1000  # prevent infinite growth
    while True:
        key = ''.join(random.choices(string.ascii_lowercase, k=5))
        value = ''.join(random.choices(string.ascii_letters + string.digits, k=random.randint(4, 15)))
        obj[key] = value
        json_str = json.dumps(obj, indent=2)
        if len(json_str.encode('utf-8')) >= target_size or len(obj) >= max_keys:
            break
    trimmed = json_str.encode('utf-8')[:target_size].decode('utf-8', errors='ignore')
    return trimmed


def generate_markdown_content(target_size):
    sections = [
        "# " + ''.join(random.choices(string.ascii_letters + " ", k=20)),
        "## " + ''.join(random.choices(string.ascii_letters + " ", k=15)),
        "- Item 1\n- Item 2\n- Item 3",
        "```python\nprint('Hello')\n```",
        "> " + ''.join(random.choices(string.ascii_letters + " ", k=50))
    ]
    content = "\n\n".join(random.choices(sections, k=10))
    return content[:target_size]


def generate_code_content(target_size):
    code_blocks = [
        "def greet(name):\n    return f\"Hello, {name}!\"\n",
        "for i in range(10):\n    print(i)\n",
        "function greet(name) {\n  return `Hello, ${name}`;\n}\n",
        "let x = 10;\nconsole.log(x);\n",
        "class Person:\n    def __init__(self, name):\n        self.name = name\n",
        "# This is a comment\nprint('Sample')\n"
    ]

    target_size = int(random.randint(1, target_size))  # ← ensure it's an int
    content = ""

    while len(content.encode('utf-8')) < target_size:
        content += random.choice(code_blocks) + "\n"

    content_bytes = content.encode('utf-8')
    trimmed_content = content_bytes[:target_size].decode('utf-8', errors='ignore')
    return trimmed_content


def generate_plain_content(target_size):
    content = ""
    while len(content) < target_size:
        line = ''.join(random.choices(string.ascii_letters + string.digits + " ", k=random.randint(30, 80)))
        content += line + "\n"
    return content[:target_size]


def generate_metadata(file_name, folder_path, depth, content_length, format_type):
    timestamp = datetime.datetime.now().isoformat()
    return (
        f"--- METADATA ---\n"
        f"File Name: {file_name}\n"
        f"Format: {format_type}\n"
        f"Folder Path: {folder_path}\n"
        f"Depth: {depth}\n"
        f"Content Size: {content_length} bytes\n"
        f"Created At: {timestamp}\n"
        f"----------------\n\n"
    )


def generate_random_content(logger, min_size, max_size):

    target_size = int(random.randint(min_size, max_size))  # ← ensure it's an int
    format_type = random.choice(["plain", "json", "markdown", "code"])
    if format_type == "json":
        logger.debug(f'creating "json" with size: {target_size} bytes')
        return generate_json_content(target_size), format_type, target_size
    elif format_type == "markdown":
        logger.debug(f'creating "mark" with size: {target_size} bytes')
        return generate_markdown_content(target_size), format_type, target_size
    elif format_type == "code":
        logger.debug(f'creating "code" with size: {target_size} bytes')
        return generate_code_content(target_size), format_type, target_size
    else:
        logger.debug(f'creating "text" with size: {target_size} bytes')
        return generate_plain_content(target_size), format_type, target_size


def create_random_files(logger, folder, depth, max_files_i, min_file_size_i, max_file_size_i):
    def counter_of_files(folder_to_check):
        file_names_i = 0
        for file_name_p in os.listdir(folder_to_check):
            fpn = os.path.join(folder_to_check, file_name_p)
            if os.path.isfile(fpn):
                file_names_i += 1
        return file_names_i

    files_in_folder = counter_of_files(folder)
    while files_in_folder < max_files_i:
        content, format_type, bytes_used = generate_random_content(min_file_size_i, max_file_size_i)
        file_name = random_filename(format_type)
        file_name = f'{file_name}.fake'
        file_path = os.path.join(folder, file_name)
        metadata = generate_metadata(file_name, folder, depth, len(content), format_type)
        logger.debug(f'Writing file: {file_name} in Folder: {folder} | file_number: {files_in_folder}')
        with open(file_path, "w") as f:
            f.write(metadata + content)
        files_in_folder = counter_of_files(folder)


def get_folder_size(path):
    total_size = 0
    total_folders_or_files = 0
    for dirpath, dirnames, filenames in os.walk(path):
        total_folders_or_files += len(dirnames)

        for filename in filenames:
            total_folders_or_files += 1
            file_path = os.path.join(dirpath, filename)
            if os.path.exists(file_path):
                total_size += os.path.getsize(file_path)


    return total_size, total_folders_or_files
