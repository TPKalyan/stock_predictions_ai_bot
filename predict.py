import subprocess
import sys

def run_script(script_name):
    print(f"\n=== Running {script_name} ===")
    try:
        # Run the script using the same Python interpreter
        subprocess.run([sys.executable, script_name], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running {script_name}: {e}")
        # Decide whether to exit or continue on error
        # For now, just continue
    print(f"=== Finished {script_name} ===\n")

def main():
    # Adjust the list below in the correct order as per your workflow:
    scripts_to_run = [
        "fetch_fundamentals.py",   # fetch/update fundamental data
        "fetch_ohlcv.py",          # fetch OHLCV price data
        "fetch_new_data.py",       # additional/new daily data fetch and processing
        "process_data.py",         # data cleaning/feature engineering
        "label_data.py",           # label dataset for ML
        "train_models.py",         # train long & short-term models
        "predict_signals.py",      # generate predictions (updates predictions.json)
        "track_positions.py"       # update positions.csv based on predictions
    ]

    for script in scripts_to_run:
        run_script(script)

    print("=== Orchestration complete! positions.csv should be updated. ===")

if __name__ == "__main__":
    main()
