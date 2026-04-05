import os
from pathlib import Path

# Define the paths to the metadata directories
metadata_2_path = "data/metadata 2 "
metadata_u_path = "data/metadata 2 copy"


def list_files_in_directory(directory_path, dir_name):
    """List all files in a directory and display them."""
    print(f"\n{'='*60}")
    print(f"Files in {dir_name}:")
    print(f"{'='*60}")
    
    if not os.path.exists(directory_path):
        print(f"Directory not found: {directory_path}")
        return
    
    try:
        files = sorted(os.listdir(directory_path))
        file_count = 0
        
        for file in files:
            file_path = os.path.join(directory_path, file)
            if os.path.isfile(file_path):
                file_count += 1
                print(f"{file_count}. {file}")
        
        print(f"\nTotal files: {file_count}")
    except Exception as e:
        print(f"Error reading directory: {e}")

if __name__ == "__main__":
    # List files in metadata 2
    list_files_in_directory(metadata_2_path, "metadata 2")
    
    # List files in metadata(u)
    list_files_in_directory(metadata_u_path, "metadata 2 copy")
    
    print(f"\n{'='*60}\n")
