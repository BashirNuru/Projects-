* ==========================================================================
* 03_forecast_kenya.do  -  train, test, then forecast Kenya to 2030
* Train on 1990-2014, test on 2015-2020 (years the models never saw).
* ==========================================================================
use "$clean/co2_panel.dta", clear
keep if country == "Kenya" & inrange(year, 1990, 2020)
keep year annual_co2
tsset year
generate double lnA  = ln(annual_co2)
generate double dlnA = D.lnA

* --- 1. Fit three simple models on the training years only ----------------
quietly summarize lnA if year == 2014
local last = r(mean)
quietly summarize dlnA if inrange(year, 1991, 2014)
local drift = r(mean)
quietly regress lnA year if year <= 2014
predict double xb_trend, xb

generate double fc_naive = exp(`last')                          if year >= 2015
generate double fc_drift = exp(`last' + `drift' * (year - 2014)) if year >= 2015
generate double fc_trend = exp(xb_trend)                        if year >= 2015

* --- 2. Score them on the test years --------------------------------------
foreach m in naive drift trend {
    generate double ape_`m' = 100 * abs(fc_`m' / annual_co2 - 1)
    quietly summarize ape_`m'
    display as text "Mean absolute % error, `m' model = " as result %5.1f r(mean)
}

* --- 3. Refit drift on all years and forecast ------------------------------
* Drift wins this one test. Over 14 rolling tests (julia/co2_analysis.jl) it
* and the trend line are about equally accurate.
quietly summarize dlnA
local mu = r(mean)
local sd = r(sd)
local n  = r(N)
quietly summarize lnA if year == 2020
local last = r(mean)

tsappend, add(10)
generate h = year - 2020 if year > 2020
generate double fc = exp(`last' + `mu' * h) / 1e6
generate double lo = exp(`last' + `mu' * h - 1.96 * `sd' * sqrt(h + h^2/`n')) / 1e6
generate double hi = exp(`last' + `mu' * h + 1.96 * `sd' * sqrt(h + h^2/`n')) / 1e6
generate double actual = annual_co2 / 1e6
list year fc lo hi if inlist(year, 2025, 2030), noobs

twoway (rarea lo hi year, color(gs13))                                  ///
       (line actual year, lwidth(medthick) lcolor(navy))                ///
       (line fc year, lwidth(medthick) lcolor(orange) lpattern(dash)),  ///
       legend(order(2 "Actual" 3 "Forecast" 1 "95% interval"))          ///
       title("Kenya: annual CO2 and forecast to 2030")                  ///
       ytitle("Million tonnes") xtitle("") graphregion(color(white))
graph export "$out/fig4_kenya_forecast.png", width(1600) replace
