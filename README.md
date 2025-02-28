# DigDeep - MLDM Coursework 2025
Project group `DigDeep` for MSc Data Science (Sep 2024/25) module `COMM055`.

## Cloning The Repo
You may need to either add a password to your account or add an ssh key. It is easier to 
[add a password](https://gitlab.surrey.ac.uk/-/user_settings/password/edit) and clone the repo using the `HTTPS` option.

## Running the Code
For the sake of consistency we will be using [conda](https://anaconda.org/) as package manager and will be starting
the project on the same base envinronment. The base env will install the following:
- `python=3.10.14`
- `jupyterlab=4.3.5`
- `matplotlib==3.10.0`
- `pandas==2.2.3`
- `gymnasium=1.0.0` (*[Gymnasium](https://gymnasium.farama.org/)*)

Any extra packages like tensorflow or pytorch will need to be installed seperately via conda.
### Setting Up
1. Clone the repository:
    ```bash
    git clone https://gitlab.surrey.ac.uk/fs00886/digdeep-mldm-2025.git
    ```
2. `cd` into the directory
    ```bash
    cd digdeep-mldm-2025
    ```
3. Setup the [conda environment](https://docs.conda.io/projects/conda/en/latest/user-guide/tasks/manage-environments.html#creating-an-environment-from-an-environment-yml-file)
    ```bash
    conda env create -f environment.yml
    ```
4. Switch to the project environment (may need to do this eveytime you open terminal)
    ```bash
    conda activate digdeep
    ```
5. (*Optional*) Set this environment as default on mac or linux
    ```bash
    echo -e "\n# Automatically activate the digdeep conda environment\nif [ -f \"$(conda info --base)/etc/profile.d/conda.sh\" ]; then\n    . \"$(conda info --base)/etc/profile.d/conda.sh\"\nfi\nconda activate digdeep" >> ~/.bashrc
    ```
6. (*Optional*) Apply the default changes to current session
    ```bash
    source ~/.bashrc
    ```
### Not Working?
If the terminal doesn't work I have attached a `requirements.txt` just make sure to use python `3.10`.