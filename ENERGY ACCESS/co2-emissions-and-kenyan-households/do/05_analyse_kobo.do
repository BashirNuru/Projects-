* ==========================================================================
* 05_analyse_kobo.do  -  household results, compared with the national figure
* ==========================================================================

* --- 1. Get Kenya's national figure from the country data -----------------
use "$clean/co2_country.dta", clear
quietly summarize co2_pc if code == "KE"
scalar kenya_pc = r(mean)
display "Kenya, national CO2 per person = " %5.3f kenya_pc " tonnes"

* --- 2. Describe the sample -------------------------------------------------
use "$clean/kobo_households.dta", clear
tabulate area_type solar, row chi2
tabulate main_cook_fuel area_type, column
tabstat co2_elec co2_cooklight co2_transport co2_hh co2_pc, ///
    by(area_type) statistics(n mean median sd) columns(statistics)

* --- 3. Compare households with the national figure -----------------------
* The national figure also covers industry, freight and public services, so
* expect households to sit below it. This describes a gap, it does not
* test whether the survey is "right".
mean co2_pc, vce(cluster county_id)
display "Household mean as % of national = " ///
    %4.1f (100 * _b[co2_pc] / kenya_pc)

graph bar (mean) co2_elec co2_cooklight co2_transport, over(area_type) stack ///
    legend(order(1 "Electricity" 2 "LPG and kerosene" 3 "Transport fuel"))   ///
    ytitle("Tonnes of CO2 per household per year")                          ///
    title("Household CO2 by source") graphregion(color(white))
graph export "$out/fig5_household_sources.png", width(1600) replace

* --- 4. What goes with higher household CO2? ------------------------------
generate lnco2pc = ln(co2_pc + 0.01)        // keeps zero-emission households
regress lnco2pc i.urban i.income_band hh_size i.grid, vce(robust)

* --- 5. Who uses solar? ----------------------------------------------------
logit solar i.urban i.income_band hh_size i.grid, vce(robust) or
margins, dydx(*)
estat classification

* --- 6. Attitudes ------------------------------------------------------------
tabulate climate_concern area_type, column
tabulate solar_barrier if solar == 0, sort
