@echo off
echo ============================================================================
echo विरासत (Virasat) - Installation Script
echo Indian Heritage Monument Recognition System
echo ============================================================================
echo.

echo Installing Python dependencies...
echo This may take 5-10 minutes depending on your internet connection.
echo.

pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ============================================================================
echo Installation complete!
echo ============================================================================
echo.

echo Next steps:
echo 1. Verify dataset: python scripts/analyze_dataset.py
echo 2. Create splits: python scripts/create_splits.py
echo 3. Train model: python scripts/train_model.py
echo.

pause
