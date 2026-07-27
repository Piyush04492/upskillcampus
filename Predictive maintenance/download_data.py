import os
import requests
import zipfile

def download_file_from_google_drive(id, destination):
    URL = "https://docs.google.com/uc?export=download"
    session = requests.Session()
    response = session.get(URL, params={'id': id}, stream=True)
    token = get_confirm_token(response)

    if token:
        params = {'id': id, 'confirm': token}
        response = session.get(URL, params=params, stream=True)

    save_response_content(response, destination)

def get_confirm_token(response):
    for key, value in response.cookies.items():
        if key.startswith('download_warning'):
            return value
    return None

def save_response_content(response, destination):
    CHUNK_SIZE = 32768
    with open(destination, "wb") as f:
        for chunk in response.iter_content(CHUNK_SIZE):
            if chunk:
                f.write(chunk)

if __name__ == "__main__":
    file_id = "1dgWM0KKOnoN9kVObbA-GahsgXPJBCT4c"
    zip_path = "CMAPSS_Data.zip"
    extract_dir = "data"

    # Step 1: Download the main zip if not already downloaded
    if not os.path.exists(zip_path):
        print("Downloading dataset from Google Drive...")
        download_file_from_google_drive(file_id, zip_path)
        print("Download complete.")
    else:
        print(f"Zip file '{zip_path}' already exists, skipping download.")

    print(f"Extracting outer zip '{zip_path}' flatly into '{extract_dir}'...")
    os.makedirs(extract_dir, exist_ok=True)
    
    inner_zip_path = None
    with zipfile.ZipFile(zip_path, 'r') as z:
        for member in z.infolist():
            if member.is_dir():
                continue
            
            basename = os.path.basename(member.filename)
            # Flatten path to avoid long name issues
            target_path = os.path.join(extract_dir, basename)
            print(f"Extracting {member.filename} -> {target_path}")
            with z.open(member) as source, open(target_path, 'wb') as target:
                target.write(source.read())
            
            if basename.endswith('.zip'):
                inner_zip_path = target_path

    # Step 2: Extract the inner zip file if found
    if inner_zip_path and os.path.exists(inner_zip_path):
        print(f"Extracting inner zip '{inner_zip_path}' to '{extract_dir}'...")
        with zipfile.ZipFile(inner_zip_path, 'r') as z_inner:
            z_inner.extractall(extract_dir)
        print("Inner zip extraction complete.")
        
        # Optionally clean up the intermediate zips to save space
        try:
            os.remove(inner_zip_path)
            print(f"Cleaned up intermediate zip '{inner_zip_path}'.")
        except Exception as e:
            print(f"Could not remove {inner_zip_path}: {e}")

    # List all files in the data directory
    files = os.listdir(extract_dir)
    print("All files in data directory:")
    for file in files:
        print(f" - {file}")
