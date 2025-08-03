Execution Instructions
This guide explains how to set up, build, and run the document analysis tool in a fully offline environment. The process is divided into a one-time online preparation step and the final offline execution.

Part 1: Online Preparation (One-Time Setup)
You must perform these steps on a machine with an internet connection.

Finalize Project Structure:
Ensure your project folder contains the following files:

main.py

utils.py

requirements.txt

Dockerfile

prepare_offline_deps.py (The script to download dependencies)

An input_data/ folder with your PDFs and JSON file.

Run the Preparation Script:
Open a terminal in your project's root directory and run the following command:

python prepare_offline_deps.py

This script will create two new folders in your project directory:

local_deps/: Contains all the necessary Python packages.

local_model/: Contains the all-MiniLM-L6-v2 AI model files.

Archive the Project:
Your project folder now contains everything needed for offline use. You can zip or copy the entire folder to a portable drive to move it to an offline machine.

Part 2: Offline Build and Execution
These steps can be performed on a machine with no internet connection, provided Docker is installed.

Build the Docker Image:
Navigate to the project's root directory in your terminal on the offline machine. Run the build command:

docker build -t doc-analyst .

This command will use the Dockerfile to create a self-contained image named doc-analyst by installing the packages from your local_deps/ folder and copying the model from local_model/. No internet is required.

Run the Analysis:
Once the image is built, you can run the analysis on your documents. Use the command appropriate for your operating system.

For Windows (PowerShell or Command Prompt):

docker run --rm -v "%cd%\input_data":/app/input -v "%cd%\output_data":/app/output doc-analyst --docs_dir /app/input/PDFs --input_json /app/input/challenge1b_input.json --output_file /app/output/challenge1b_output.json

For macOS or Linux:

docker run --rm -v "$(pwd)/input_data":/app/input -v "$(pwd)/output_data":/app/output doc-analyst --docs_dir /app/input/PDFs --input_json /app/input/challenge1b_input.json --output_file /app/output/challenge1b_output.json

Check the Output:
After the script finishes, the results will be saved in a new output_data/ folder within your project directory.
