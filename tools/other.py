import os
import time
import json
import timeit


def do_file_structure(this_layout):
    global target_path
    global target_folder
    global min_depth
    global max_depth
    global min_width
    global max_width
    global min_files
    global max_files
    global min_file_size
    global max_file_size
    global cleanup_folders

    target_path = this_layout["target_path"]
    target_folder = this_layout["target_folder"]
    min_depth = int(this_layout["min_depth"])
    max_depth = int(this_layout["max_depth"])
    min_width = int(this_layout["min_width"])
    max_width = int(this_layout["max_width"])
    min_files = int(this_layout["min_files"])
    max_files = int(this_layout["max_files"])
    min_file_size = int(this_layout["min_file_size"])
    max_file_size = int(this_layout["max_file_size"])
    min_file_size = round(min_file_size * 1024 * 1024)
    max_file_size = round(max_file_size * 1024 * 1024)
    cleanup_folders = this_layout["cleanup_folders"]

    target_folder_complete_path = os.path.join(str(target_path), str(target_folder))
    os.makedirs(target_folder_complete_path, exist_ok=True)

    logger.info(" ")
    logger.info(" ")
    logger.info("########################################################################################")
    logger.info(f'target_path:                  {target_path}')
    logger.info(f'target_folder:                {target_folder}')
    logger.info(f'target_folder_complete_path:  {target_folder_complete_path}')
    logger.info(f'min_depth:                    {min_depth}')
    logger.info(f'max_depth:                    {max_depth}')
    logger.info(f'min_width:                    {min_width}')
    logger.info(f'max_width:                    {max_width}')
    logger.info(f'min_files:                    {min_files}')
    logger.info(f'max_files:                    {max_files}')
    logger.info(f'min_file_size:                {min_file_size} bytes')
    logger.info(f'max_file_size:                {max_file_size} bytes')
    logger.info(f'cleanup_folders:              {cleanup_folders}')
    logger.info("########################################################################################")
    logger.info(" ")
    logger.info(" ")
    time.sleep(5)

    list_of_testing_folders = []
    current_depth = 0

    while current_depth < max_depth:
        current_depth += 1
        current_width = 0
        while current_width < max_width:
            current_width += 1
            deep = str(current_depth).zfill(3)
            wide = str(current_width).zfill(3)

            remote_folder_name = f'{deep}x{wide}'
            remote_folder_path_name =  os.path.join(target_folder_complete_path, remote_folder_name)

            logger.info(f'remote_folder_path_name:   {remote_folder_path_name}' )

            if not cleanup_folders and os.path.exists(remote_folder_path_name):
                create_folder_structure = True
            elif cleanup_folders and os.path.exists(remote_folder_path_name):
                create_folder_structure = True
                logger.info(f'REMOVING_FOLDER: {remote_folder_path_name} could take a while depending on size.')
                remove_directory_recursively(remote_folder_path_name)
                time.sleep(.1)
            elif not os.path.exists(remote_folder_path_name):
                create_folder_structure = True
            else:
                create_folder_structure = False

            logger.info(f'create_folder_structure: {create_folder_structure}')
            if create_folder_structure:
                start_create = timeit.default_timer()
                create_structure(remote_folder_path_name, current_depth, current_width)
                size_in_bytes, file_count = get_folder_size(remote_folder_path_name)
                size_in_mb = f"{size_in_bytes / (1024 ** 2):.2f} MB"
                size_in_gb = f"{size_in_bytes / (1024 ** 3):.2f} GB"
                finish_create = timeit.default_timer()
                create_elapsed = finish_create - start_create
                create_elapsed = round(create_elapsed, 2)
                logger.info(f'Finished Create : {remote_folder_name} | Seconds: {create_elapsed} | Files: {file_count} | bytes: {size_in_bytes} | {size_in_mb} | {size_in_gb}')
                logger.info(' ')
                logger.info(' ')
                logger.info(' ')
                logger.info(' ')
                logger.info(' ')
                k = {
                    "remote_folder_path_name": remote_folder_path_name,
                    "remote_file_count": file_count,
                    "remote_size_mb": size_in_mb,
                    "remote_size_gb": size_in_gb
                }
                list_of_testing_folders.append(k)
    return list_of_testing_folders
