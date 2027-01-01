* ==========================================================================
* 02_analyse_co2.do  -  who emits, how unequal it is, and what explains it
* ==========================================================================

* --- 1. Global annual emissions -------------------------------------------
use "$clean/co2_panel.dta", clear
collapse (sum) annual_co2, by(year)
generate annual_gt = annual_co2 / 1e9
label variable annual_gt "Billion tonnes of CO2 per year"
list year annual_gt if inlist(year, 1950, 1990, 2000, 2010, 2019, 2020), noobs
twoway line annual_gt year if year >= 1850, lwidth(medthick)        ///
    title("Global annual CO2 emissions, 1850-2020")                 ///
    ytitle("Billion tonnes") xtitle("") graphregion(color(white))
graph export "$out/fig1_global.png", width(1600) replace

* --- 2. Historical against current emitters -------------------------------
use "$clean/co2_country.dta", clear
quietly summarize cum_co2
generate share_cum = 100 * cum_co2 / r(sum)
quietly summarize avg_co2
generate share_now = 100 * avg_co2 / r(sum)
label variable share_cum "% of world cumulative CO2, 1750-2020"
label variable share_now "% of world annual CO2, 2016-2020"

gsort -cum_co2
list country share_cum share_now co2_pc in 1/10, noobs
export excel country code cum_co2 avg_co2 share_cum share_now co2_pc ///
    using "$out/table1_countries.xlsx", firstrow(variables) replace

graph hbar (asis) share_cum share_now in 1/10,                       ///
    over(country, sort(1) descending)                                ///
    legend(order(1 "Cumulative 1750-2020" 2 "Annual 2016-2020"))     ///
    ytitle("% of world total") graphregion(color(white))             ///
    title("Ten largest historical emitters")
graph export "$out/fig2_top10.png", width(1600) replace

* --- 3. Inequality between countries: Gini coefficient --------------------
foreach v in cum_co2 avg_co2 {
    sort `v'
    generate double ix = _n * `v'
    quietly summarize `v'
    local total = r(sum)
    local n = r(N)
    quietly summarize ix
    local gini = 2 * r(sum) / (`n' * `total') - (`n' + 1) / `n'
    display as text "Gini of `v' across `n' countries = " as result %5.3f `gini'
    drop ix
}

* --- 4. Regression: do population and land area explain emissions? --------
generate lnco2  = ln(avg_co2)               // zero emitters become missing
generate lnpop  = ln(pop2022)
generate lnarea = ln(area_km2)
regress lnco2 lnpop lnarea, vce(robust)
estimates store scale_model
predict resid if e(sample), residuals
label variable resid "Residual: above 0 = emits more than its size predicts"
gsort -resid
list country co2_pc resid if !missing(resid) & _n <= 5, noobs
list country co2_pc resid if country == "Kenya", noobs

* Diagnostics on the same model
quietly regress lnco2 lnpop lnarea
estat vif
estat hettest

* --- 5. East Africa --------------------------------------------------------
use "$clean/co2_panel.dta", clear
keep if inlist(country, "Kenya", "Uganda", "Tanzania", "Rwanda", "Burundi") ///
      | inlist(country, "Ethiopia", "South Sudan", "Somalia",               ///
                        "Democratic Republic of Congo")
generate annual_mt = annual_co2 / 1e6
label variable annual_mt "Million tonnes of CO2 per year"

preserve
    keep if inlist(year, 2000, 2019)
    keep country year annual_mt
    reshape wide annual_mt, i(country) j(year)
    generate growth = 100 * ((annual_mt2019 / annual_mt2000)^(1/19) - 1)
    label variable growth "Average growth per year, 2000-2019 (%)"
    gsort -growth
    list country annual_mt2000 annual_mt2019 growth, noobs
    export excel using "$out/table2_east_africa.xlsx", firstrow(variables) replace
restore

twoway (line annual_mt year if country == "Kenya",    lwidth(thick))      ///
       (line annual_mt year if country == "Ethiopia", lwidth(medthick))   ///
       (line annual_mt year if country == "Tanzania", lwidth(medthick))   ///
       (line annual_mt year if country == "Uganda",   lwidth(medthick))   ///
       if year >= 1990,                                                   ///
       legend(order(1 "Kenya" 2 "Ethiopia" 3 "Tanzania" 4 "Uganda"))      ///
       title("Annual CO2 emissions, 1990-2020")                           ///
       ytitle("Million tonnes") xtitle("") graphregion(color(white))
graph export "$out/fig3_east_africa.png", width(1600) replace
