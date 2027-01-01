* ==========================================================================
* 01_clean_co2.do  -  import, clean and restructure the country CO2 file
* Input : data/raw/co2_emission_by_countries.csv
* Output: data/clean/co2_panel.dta    (country-year)
*         data/clean/co2_country.dta  (one row per country)
* ==========================================================================

* --- 1. Import everything as text so nothing is silently converted ---------
import delimited using "$raw/co2_emission_by_countries.csv", ///
    varnames(nonames) stringcols(_all) bindquote(strict)      ///
    encoding("ISO-8859-1") clear
drop in 1                                   // row 1 holds the column names

rename (v1 v2 v3 v4 v5 v6 v7 v8 v9) ///
       (country code calling year cum_co2 pop2022 area_km2 pct_world density)

assert _N == 59620                          // 220 countries x 271 years

* --- 2. Convert text to numbers -------------------------------------------
destring year cum_co2 pop2022 area_km2, replace
drop calling pct_world density              // not used in the analysis

* --- 3. Repair missing ISO codes ------------------------------------------
* Seven places have a blank code in the source. Namibia's code really is "NA".
replace code = "RU" if country == "Russia"
replace code = "KR" if country == "South Korea"
replace code = "SY" if country == "Syria"
replace code = "TZ" if country == "Tanzania"
replace code = "TW" if country == "Taiwan"
replace code = "RE" if country == "Reunion"
replace code = "SH" if country == "Saint Helena"
assert code != ""

* --- 4. Declare the panel --------------------------------------------------
isid country year
encode country, generate(cid)
xtset cid year

* --- 5. KEY STEP: the source column is a RUNNING TOTAL since 1750 ----------
* Proof: it never falls, for any country, in any year.
generate double annual_co2 = D.cum_co2
assert annual_co2 >= 0 if !missing(annual_co2)

* --- 6. Labels -------------------------------------------------------------
label variable country    "Country or territory"
label variable code       "ISO 2-letter code"
label variable year       "Year"
label variable cum_co2    "Cumulative CO2 since 1750 (tonnes)"
label variable annual_co2 "Annual CO2 (tonnes), first difference"
label variable pop2022    "Population in 2022 (one value per country)"
label variable area_km2   "Land area (sq km)"

compress
save "$clean/co2_panel.dta", replace

* --- 7. One row per country, using the 2016-2020 average ------------------
* Averaging five years smooths rounding in the US, China and Russia series
* (totals above 100 billion tonnes are stored to the nearest billion).
preserve
    keep if inrange(year, 2016, 2020)
    collapse (mean) avg_co2 = annual_co2 (max) cum_co2 = cum_co2 ///
             (first) code pop2022 area_km2, by(country)
    generate double co2_pc = avg_co2 / pop2022
    label variable avg_co2 "Average annual CO2, 2016-2020 (tonnes)"
    label variable cum_co2 "Cumulative CO2, 1750-2020 (tonnes)"
    label variable co2_pc  "CO2 per person (t, 2016-20 average / 2022 population)"
    assert _N == 220
    save "$clean/co2_country.dta", replace
restore
