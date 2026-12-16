@echo off
REM ==========================================================================
REM  V9.1 supplementary arm - one-shot runner for the home PC (Windows + Ollama)
REM
REM  run_supp_pc.bat                declare-three-model run (gemma4:12b, gemma4:26b, qwen2.5:32b)
REM  run_supp_pc.bat gemma4:12b     a single model (add more tags after it)
REM  run_supp_pc.bat dry            rebuild the inputs and print the plan (no model call)
REM  run_supp_pc.bat preflight      machine + Ollama + model snapshot, then model presence check
REM  run_supp_pc.bat validate       re-validate saved batches and exports
REM  run_supp_pc.bat analyze        score the exports against R0/R1/R2 and gpt-5.5
REM  run_supp_pc.bat seed           build the new-seed set, score the rule arms on it
REM
REM  Everything is resumable: close the window and re-run the same command.
REM  Model order matters - finish one model and unload it before the next.
REM ==========================================================================
setlocal enabledelayedexpansion
pushd "%~dp0..\..\..\.."
set "PY=python -X utf8"
set "SUPP=paper\eval\review\supp"

if /i "%~1"=="dry" goto :dry
if /i "%~1"=="preflight" goto :preflight
if /i "%~1"=="validate" goto :validate
if /i "%~1"=="analyze" goto :analyze
if /i "%~1"=="seed" goto :seed
goto :models

:dry
%PY% %SUPP%\run_supp_local_raters.py --dry-run || goto :fail
goto :end

:preflight
powershell -NoProfile -ExecutionPolicy Bypass -File "%SUPP%\pc_preflight.ps1"
%PY% %SUPP%\run_supp_local_raters.py --preflight || goto :fail
goto :end

:models
set "MODELS=%~1 %~2 %~3"
if "%~1"=="" set "MODELS=gemma4:12b gemma4:26b qwen2.5:32b"
echo [1/4] verifying the frozen inputs against the archived runs
%PY% %SUPP%\run_supp_local_raters.py --dry-run || goto :fail
echo [2/4] labelling 314 cases with: !MODELS!
%PY% %SUPP%\run_supp_local_raters.py --models !MODELS! || goto :fail
echo [3/4] validating batches and exports
%PY% %SUPP%\validate_supp_local_raters.py || goto :fail
echo [4/4] analysing
%PY% %SUPP%\analyze_supp_models.py || goto :fail
echo.
echo Done. Exports: paper\eval\review\cases\rater_results\v9_1_supp_models\
echo Report:  paper\eval\review\results\v9_1_supp_models\supp_analysis.md
goto :end

:validate
%PY% %SUPP%\validate_supp_local_raters.py || goto :fail
goto :end

:analyze
%PY% %SUPP%\analyze_supp_models.py || goto :fail
goto :end

:seed
%PY% %SUPP%\gen_supp_seed_cases.py || goto :fail
%PY% %SUPP%\evaluate_supp_seed.py || goto :fail
goto :end

:fail
echo.
echo *** step failed - the run is resumable: fix the cause and run the same command again ***
pause
popd
exit /b 1

:end
popd
pause
exit /b 0
