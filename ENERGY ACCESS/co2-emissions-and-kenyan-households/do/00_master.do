* ==========================================================================
* 00_master.do  -  runs the whole project in order
* BEFORE RUNNING: change Stata's working directory to the project folder:
*     cd "C:/Users/yourname/Documents/co2_kobo_stata_project"
*     do do/00_master.do
* Needs Stata 14 or newer. No user-written packages are required.
* ==========================================================================
version 14
clear all
set more off
capture log close _all

global root  "`c(pwd)'"
global raw   "$root/data/raw"
global clean "$root/data/clean"
global out   "$root/output"
capture mkdir "$clean"
capture mkdir "$out"

* Stop early if the working directory is wrong
confirm file "$raw/co2_emission_by_countries.csv"

* The Kobo export to analyse. It points at the SIMULATED test file for now.
* After fieldwork, save your real export in data/raw and change this line.
global kobofile "$raw/kobo_export_TEST_SIMULATED.csv"

log using "$out/project_log.txt", text replace

do "$root/do/01_clean_co2.do"
do "$root/do/02_analyse_co2.do"
do "$root/do/03_forecast_kenya.do"
do "$root/do/04_clean_kobo.do"
do "$root/do/05_analyse_kobo.do"

log close
