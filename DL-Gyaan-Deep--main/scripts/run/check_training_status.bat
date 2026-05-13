@echo off
echo ============================================================================
echo विरासत (Virasat) - Training Status Check
echo ============================================================================
echo.

echo Checking training progress...
echo.

echo === Stage 1 History ===
python -c "import pandas as pd; import os; path='logs/stage1_history.csv'; print(pd.read_csv(path).tail() if os.path.exists(path) else 'Stage 1 not started yet')" 2>nul

echo.
echo === Stage 2 History ===
python -c "import pandas as pd; import os; path='logs/stage2_history.csv'; print(pd.read_csv(path).tail() if os.path.exists(path) else 'Stage 2 not started yet')" 2>nul

echo.
echo === Test Results ===
python -c "import json; import os; path='logs/test_results.json'; print(json.dumps(json.load(open(path)), indent=2) if os.path.exists(path) else 'Training not complete yet')" 2>nul

echo.
echo === Model Files ===
dir /B models\*.h5 2>nul
dir /B checkpoints\*.h5 2>nul

echo.
echo ============================================================================
pause
