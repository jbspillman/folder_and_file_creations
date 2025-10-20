from tools.tools import remove_directory_recursively, get_folder_size
from tools.tools import generate_random_content, generate_metadata, random_filename

import os
import random
import string

global exit_code
exit_code = 0


def random_name(length=12):
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))


def random_file(path, min_size, max_size):
    size = random.randint(min_size, max_size)
    with open(path, "wb") as f:
        f.write(os.urandom(size))
    return size


def create_random_data(logger, params):
    target_folder = params["target_folder"]
    folders_deep = params["folders_deep"]
    folders_wide = params["folders_wide"]
    files_minimum = params["files_minimum"]
    files_maximum = params["files_maximum"]
    size_minimum = params["size_minimum"]
    size_maximum = params["size_maximum"]
    overwrite_folders = params["overwrite_folders"]
    overwrite_files = params["overwrite_files"]
    
    global current_depth
    global exit_code
    current_depth = 0
    exit_code = 0
    
    def create_subfolder_data(base_path, current_depth):
        global exit_code
        current_depth += 1
        
        if current_depth >= folders_deep:
            size_of_folder = get_folder_size(target_folder)
            logger.info(f'finished folder: {target_folder} {size_of_folder}')
            return target_folder, size_of_folder

        logger.info(f'currently operating at depth of : {current_depth} in {target_folder}')
        
        
        # Create a number of folders at this level  # for _ in range(random.randint(1, folders_wide)):
        for _ in range(folders_wide):
            folder_name = random_name()
            folder_path = os.path.join(base_path, folder_name)

            try:
                os.makedirs(folder_path, exist_ok=True)
            except OSError as e0:
                size_errors = get_folder_size(folder_path)
                logger.critical(f'ERROR: E0 {e0}')
                current_depth += 10000000000000000
                return folder_path, size_errors

            # Create random files in this folder
            num_files = random.randint(files_minimum, files_maximum)
            pad_num_files = str(num_files).zfill(4)
            y = 0
            for _ in range(num_files):
                
                if exit_code != 0:
                    break

                content, format_type, bytes_used = generate_random_content(logger, size_minimum, size_maximum)
                file_name = random_filename(format_type)

                logger.debug(f'File and Format: {file_name} {format_type}')
                file_path = os.path.join(folder_path, file_name)
                
                if not os.path.exists(file_path):

                    filename_without_extension, extension = os.path.splitext(file_name)
                    file_name_urandom = f'{filename_without_extension}_urandom{extension}'
                    file_path_urandom = os.path.join(folder_path, file_name_urandom)

                    metadata = generate_metadata(file_name, folder_path, current_depth, len(content), format_type)
                    
                    ''' Write the REAL Data file. '''
                    try:
                        with open(file_path, "w") as f:
                            f.write(metadata + content)
                        """
                        1048576 bytes ==  1 megabyte
                        """
                        mbs_used = round(bytes_used / 1048576)
                        
                        y += 1
                        pad_yyyy = str(y).zfill(4)
                        
                        logger.info(f'[REAL_DATA]: {format_type} | Size: {bytes_used} bytes ({mbs_used} mb)| {pad_yyyy} of {pad_num_files} | {file_path}')
                    except OSError as e1:
                        size_error1 = get_folder_size(folder_path)
                        logger.critical(f'[REAL_DATA]: E1 FULL {folder_path}')
                        exit_code = 1
                        current_depth += 10000000000000000
                        return folder_path, size_error1
                    except Exception as e2:
                        size_error2 = get_folder_size(folder_path)
                        logger.critical(f'[REAL_DATA]: E2 {target_folder} {e2}')
                        exit_code = 2
                        current_depth += 10000000000000000
                        return folder_path, size_error2


                    ''' Write the RANDOM Data file. '''
                    try:
                        rsize_used = random_file(file_path_urandom, bytes_used, bytes_used)
                        
                        y += 1
                        pad_yyyy = str(y).zfill(4)
                        logger.info(f'[RAND_DATA]: {format_type} | Size: {bytes_used} bytes ({mbs_used} mb)| {pad_yyyy} of {pad_num_files} | {file_path}')
                    except OSError as e3:
                        size_error3 = get_folder_size(folder_path)
                        logger.critical(f'[RAND_DATA]: E3 FULL {folder_path}')
                        exit_code = 3
                        current_depth += 10000000000000000
                        return folder_path, size_error3
                    except Exception as e4:
                        size_error4 = get_folder_size(folder_path)
                        logger.critical(f'[RAND_DATA]: E4 {target_folder} {e4}')
                        exit_code = 4
                        current_depth += 10000000000000000
                        return folder_path, size_error4


            # Recurse into subfolders
            logger.info(f'currently operating at depth of : {current_depth}')
            create_subfolder_data(folder_path, current_depth + 1)

        # Made it beyond the loop
        size_of_folder = get_folder_size(target_folder)
        logger.info(f'finished folder: {target_folder} {size_of_folder}')
        return target_folder, size_of_folder


    # ############################################################################################################### #

    try:
        os.makedirs(target_folder, exist_ok=True)
        create_subfolder_data(target_folder, current_depth)
    except OSError as os_error:
        logger.critical(f'[START CREATES]: FULL {target_folder}')
        current_depth += 10000000000000000
        pass    

    # finished now return folder size.
    size_of_path, folders_files = get_folder_size(target_folder)
    logger.info(f'EXITING FOLDER PATH: {target_folder} @ {size_of_path} bytes with: {folders_files} folders-or-files.')
    return target_folder, size_of_path
    
    