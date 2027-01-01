* ==========================================================================
* 04_clean_kobo.do  -  import and clean the KoboToolbox export
* Kobo settings: CSV, "XML values and headers", groups in headers OFF.
* Kobo's CSV is separated by semicolons, not commas.
* ==========================================================================
import delimited using "$kobofile", delimiter(";") varnames(1) ///
    bindquote(strict) stripquotes(yes) encoding("UTF-8") case(lower) clear

capture confirm numeric variable enumerator
if _rc {
    quietly count if enumerator == "TEST"
    if r(N) > 0 {
        display as error "WARNING: this file holds SIMULATED test records."
        display as error "Do not report any result from it."
    }
}

* Kobo puts quotes round every value, so make sure numbers are numbers.
* If destring reports non-numeric characters, fix those records first.
destring resp_age hh_size income_band climate_concern elec_kwh lpg_kg      ///
    kerosene_l petrol_l diesel_l charcoal_kg firewood_kg co2_pc_form, replace

* --- 1. Keep valid interviews ----------------------------------------------
count
keep if consent == "yes"
duplicates drop _uuid, force
keep if resp_age >= 18 & !missing(resp_age)

* --- 2. Skipped quantity questions mean "none used" -----------------------
foreach v in elec_kwh lpg_kg kerosene_l petrol_l diesel_l charcoal_kg firewood_kg {
    replace `v' = 0 if missing(`v')
}

* --- 3. Range checks: list suspicious rows, then decide case by case ------
list _id hh_size elec_kwh lpg_kg petrol_l diesel_l ///
    if hh_size > 15 | elec_kwh > 500 | lpg_kg > 40 | petrol_l > 300 | diesel_l > 400

* --- 4. Household CO2 -------------------------------------------------------
* kg CO2 per unit. Fuels: IPCC 2006 default carbon content and heating value,
* with densities of 0.74 (petrol), 0.84 (diesel), 0.80 (kerosene) kg per litre.
* Grid: UNFCCC ASB0050-2020 combined margin for Kenya. Update if you have
* a newer average grid factor.
scalar ef_grid = 0.3174      // per kWh
scalar ef_lpg  = 2.985       // per kg
scalar ef_kero = 2.52        // per litre
scalar ef_pet  = 2.27        // per litre
scalar ef_die  = 2.68        // per litre

generate co2_elec      = 12 * elec_kwh * ef_grid / 1000
generate co2_cooklight = 12 * (lpg_kg * ef_lpg + kerosene_l * ef_kero) / 1000
generate co2_transport = 12 * (petrol_l * ef_pet + diesel_l * ef_die) / 1000
generate co2_hh        = co2_elec + co2_cooklight + co2_transport
generate co2_pc        = co2_hh / hh_size

* Charcoal and firewood are recorded but left out of the fossil total, to
* match the country file, which appears to cover fossil fuels and cement only.
generate uses_biomass = charcoal_kg > 0 | firewood_kg > 0

* Cross-check against the total that the Kobo form calculated on the phone
capture confirm variable co2_pc_form
if !_rc {
    generate gap = abs(co2_pc - co2_pc_form)
    quietly summarize gap
    display "Largest gap between Stata and the phone calculation = " %6.4f r(max)
    if r(max) >= 0.01 & r(max) < . {
        display as error "CHECK: some totals differ from the phone calculation."
    }
    drop gap
}

* County as a number, for clustering
encode county, generate(county_id)

* --- 5. Recode for analysis ------------------------------------------------
generate urban     = area_type == "urban"
generate grid      = has_grid  == "yes"
generate solar     = has_solar == "yes"
label define yn 0 "No" 1 "Yes"
label values urban grid solar uses_biomass yn

label define inc 1 "Below 10,000" 2 "10,000-29,999" 3 "30,000-59,999" ///
                 4 "60,000 or more"
label values income_band inc                // 9 = prefer not to say
replace income_band = . if income_band == 9

label variable co2_elec      "Electricity (t CO2/year)"
label variable co2_cooklight "LPG and kerosene (t CO2/year)"
label variable co2_transport "Transport fuel (t CO2/year)"
label variable co2_hh        "Household CO2 (t/year)"
label variable co2_pc        "Household CO2 per person (t/year)"
label variable solar         "Household uses solar"
label variable urban         "Urban"
label variable grid          "Connected to the grid"
label variable hh_size       "Household size"
label variable income_band   "Monthly household income (KES)"

save "$clean/kobo_households.dta", replace
