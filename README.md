# DigDeep - MLDM Coursework 2025
Project group `DigDeep` for MSc Data Science (Sep 2024/25) module `COMM055`.

## Cloning The Repo
You may need to either add a password to your account or add an ssh key. It is easier to 
[add a password](https://gitlab.surrey.ac.uk/-/user_settings/password/edit) and clone the repo using the `HTTPS` option.

## Running the Code
For the sake of consistency we will be using `Virtual environment` as environment and will be starting
the project on the same base envinronment. The base env will install the following:
- `python=3.10.14`
- `jupyterlab=4.3.5`
- `matplotlib==3.10.0`
- `pandas==2.2.3`
- `gymnasium=1.0.0` (*[Gymnasium](https://gymnasium.farama.org/)*)

Any extra packages like tensorflow or pytorch will need to be installed seperately via pip.
### Setting Up
1. Clone the repository:
    ```bash
    git clone https://gitlab.surrey.ac.uk/fs00886/digdeep-mldm-2025.git
    ```
2. `cd` into the directory
    ```bash
    cd digdeep-mldm-2025
    ```
3. Setup the virtual environment
    ```bash
    python3 -m venv digdeep
    ```
4. Switch to the project environment with either of these commands (may need to do this eveytime you open terminal)
    ```bash
    source digdeep/bin/activate # linux or macos
    ```
    ```bash
    digdeep\Scripts\activate.bat # windows
    ```
5. install the requirements from `requirements.txt`
    ```bash
    pip install -r requirements.txt
    ```
6. (*important*) make sure you have [SWI-Prolog](https://www.swi-prolog.org/build/unix.html) installed.(preinstalled on lab machines)