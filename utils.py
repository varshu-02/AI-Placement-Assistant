import os


RESUME_FOLDER = "resumes"

def save_resume(student_id, filename, file_data):

    os.makedirs(RESUME_FOLDER, exist_ok=True)

    safe_filename = os.path.basename(filename)

    file_path = os.path.join(
        RESUME_FOLDER,
        f"{student_id}_{safe_filename}"
    )

    with open(file_path, "wb") as file:
        file.write(file_data)

    return file_path


def get_resume_path(student_id, filename):

    safe_filename = os.path.basename(filename)

    return os.path.join(
        RESUME_FOLDER,
        f"{student_id}_{safe_filename}"
    )