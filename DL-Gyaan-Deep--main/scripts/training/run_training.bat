@echo off
echo ============================================================================
echo विरासत (Virasat) - Model Training
echo Indian Heritage Monument Recognition System
echo ============================================================================
echo.

echo Starting model training...
echo This will take 2-4 hours on GPU (8-12 hours on CPU)
echo.

python scripts/train_model.py

echo.
echo ============================================================================
echo Training complete!
echo ============================================================================
pause
