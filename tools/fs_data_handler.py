from tools.create_fs_structure import create_random_data, random_name
from datetime import datetime
from queue import Queue
import threading
import time
import os


print_lock = threading.Lock()


def thread_the_workers(logger, queued_items):  # The threader thread pulls a worker from the queue and processes it
    while True:
        work_item = queued_items.get()  # gets a worker from the queue
        logger.debug(f'checking out work item from queue: {work_item}')
        create_random_data(logger, work_item) # Run the example job with the avail worker in queue (thread)
        queued_items.task_done()  # completed with the job


def fs_creator(logger, fs_options, max_threads=10):
    queue_of_items = Queue()  # Create the queue and threader

    target_folder = fs_options.pop("target_folder", None)
    max_threads = fs_options.pop("target_sub_folders")

    folders_deep = fs_options["folders_deep"]
    folders_wide = fs_options["folders_wide"]
    files_minimum = fs_options["files_minimum"]
    files_maximum = fs_options["files_maximum"]
    size_minimum = fs_options["size_minimum"]
    size_maximum = fs_options["size_maximum"]
    overwrite_folders = fs_options["overwrite_folders"]
    overwrite_files = fs_options["overwrite_files"]


    for x in range(max_threads):  # how many threads are we going to allow for
        t = threading.Thread(target=thread_the_workers, args=(logger, queue_of_items))
        t.daemon = True  # classifying as a daemon, so they will die when the main dies
        t.start()  # begins, must come after daemon definition

    for x in range(max_threads):
        x += 1

        pad_xxx = str(x).zfill(4)
        random_folder_name = random_name()
        current_datetime = datetime.now()
        formatted_datetime = current_datetime.strftime("%Y%m%d_%H%M%S")
        destination_folder = f'{pad_xxx}_{formatted_datetime}_{random_folder_name}'
        destination_path = os.path.join(target_folder, destination_folder)

        new_option = {
            "target_folder": destination_path,
            "folders_deep": folders_deep,
            "folders_wide": folders_wide,
            "files_minimum": files_minimum,
            "files_maximum": files_maximum,
            "size_minimum": size_minimum,
            "size_maximum": size_maximum,
            "overwrite_folders": overwrite_folders,
            "overwrite_files": overwrite_files
        }
        queue_of_items.put(new_option)
        time.sleep(.1)

    queue_of_items.join()  # wait until the thread terminates.
    return True
    

def setup_fs_environment(logger, work_dict):
    logger.info(f'entered....')
    status = fs_creator(logger, work_dict)
    return status
