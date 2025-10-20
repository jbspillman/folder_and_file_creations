from tools.tools import the_logger, unix_disk_space_checker, clean_drive_space
from tools.fs_data_handler import setup_fs_environment
import sys
import os


path_argument = None
if len(sys.argv) > 1:
    path_argument = sys.argv[1]
    print(f"path_argument provided:, {path_argument}!")


def main():
    logger = the_logger()


    ''' Define the job parameters '''

    target_sub_folders = 125                         # multiplier for threading purposes.
    folders_deep = 2                                 # how many levels deep
    folders_wide = 4                                 # max folders per level
    files_minimum = 1                                # min files per folder
    files_maximum = 100                              # max files per folder

    size_minimum_mb = 1                              # min size in Megabyte (MB)
    size_maximum_mb = 5                              # max size in Megabyte (MB)

    overwrite_folders = False                        # if folder exists, remove and recreate.
    overwrite_files = False                          # if files exist, remove and recreate.

    # top folder where data will be created.
    '''
    Filesystem                                 Size  Used Avail Use% Mounted on
    
    RW
    ps01-3.beastmode.local.net:/ifs/DATA/ps01  235G  3.7G  165G   3% /mnt/Drives/ps01_ps01
    ps01-3.beastmode.local.net:/ifs/DATA/ps03  235G  3.7G  165G   3% /mnt/Drives/ps01_ps03
    
    RO
    ps03-3.beastmode.local.net:/ifs/DATA/ps01  235G  2.9G  166G   2% /mnt/Drives/ps03_ps01
    ps03-3.beastmode.local.net:/ifs/DATA/ps03  235G  2.9G  166G   2% /mnt/Drives/ps03_ps03
    '''
    
    target_folders = [
        '/mnt/Drives/ps01_ps01',
        '/mnt/Drives/ps01_ps03',
    ]

    """
    1048576 bytes ==  1 megabyte
    """
    min_size = round(size_minimum_mb * 1048576)
    size_minimum = min_size

    max_size = round(size_maximum_mb * 1048576)
    size_maximum = max_size
    
    if path_argument is not None:
        if os.path.exists(path_argument):
            target_folders = [path_argument]
        else:
            print(f'cannot access : {path_argument}')
            exit(3)
    
    for target_folder in target_folders:
        logger.info(f'STARTING THE FS CREATOR TOOL')

        if os.name != 'nt':
            is_full = unix_disk_space_checker(logger, target_folder)
            if is_full:
                clean_drive_space(logger, target_folder)

        fs_details = {
            "target_folder": target_folder,
            "target_sub_folders": target_sub_folders,
            "folders_deep": folders_deep,
            "folders_wide": folders_wide,
            "files_minimum": files_minimum,
            "files_maximum": files_maximum,
            "size_minimum": size_minimum,
            "size_maximum": size_maximum,
            "overwrite_folders": overwrite_folders,
            "overwrite_files": overwrite_files
        }
        setup_fs_environment(logger, fs_details)

        if os.name != 'nt':
            is_full = unix_disk_space_checker(logger, target_folder)
            if is_full:
                clean_drive_space(logger, target_folder)

        logger.info(f'FINISHED THE FS CREATOR TOOL')


if __name__ == "__main__":
    main()
