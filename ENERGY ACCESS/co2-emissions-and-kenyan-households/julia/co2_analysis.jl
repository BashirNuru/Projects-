# =============================================================================
# co2_analysis.jl - analysis of CO2 emissions by country, 1750-2020
#
# Run from the project folder:      julia julia/co2_analysis.jl
# Or give the path to the CSV:      julia co2_analysis.jl path/to/file.csv
#
# Uses only Julia's standard library, so there are no packages to install.
# Results are printed and saved in julia/results/ (report.html + CSV tables).
# =============================================================================
using Statistics, LinearAlgebra, Random, Printf

const HERE = @__DIR__
const CSV  = isempty(ARGS) ?
    joinpath(HERE, "..", "data", "raw", "co2_emission_by_countries.csv") : ARGS[1]
const OUT  = mkpath(joinpath(HERE, "results"))

# --- 1. Load ------------------------------------------------------------------
"Split one CSV line, respecting commas inside quotation marks."
function splitcsv(line)
    fields, buf, quoted = String[], IOBuffer(), false
    for c in line
        if c == '"'
            quoted = !quoted
        elseif c == ',' && !quoted
            push!(fields, String(take!(buf)))
        else
            print(buf, c)
        end
    end
    push!(fields, String(take!(buf)))
end

num(s) = something(tryparse(Float64, s), NaN)

"Return country names, years, a year x country matrix of totals, population, area."
function load(path)
    text = String(Char.(read(path)))            # the file is Latin-1, not UTF-8
    rows = [splitcsv(l) for l in eachline(IOBuffer(text)) if !isempty(l)][2:end]
    countries = unique(r[1] for r in rows)
    years = sort(unique(parse(Int, r[4]) for r in rows))
    col = Dict(c => j for (j, c) in enumerate(countries))
    total = fill(NaN, length(years), length(countries))
    pop, area = fill(NaN, length(countries)), fill(NaN, length(countries))
    for r in rows
        j = col[r[1]]
        total[parse(Int, r[4]) - years[1] + 1, j] = num(r[5])
        pop[j], area[j] = num(r[6]), num(r[7])
    end
    @assert length(rows) == length(countries) * length(years) "rows missing or repeated"
    @assert !any(isnan, total)
    return countries, years, total, pop, area
end

countries, years, total, pop, area = load(CSV)
ncountry = length(countries)
@printf("Loaded %d countries x %d years\n", ncountry, length(years))

# --- 2. Running total -> annual emissions ---------------------------------------
# The source column accumulates since 1750. It never falls, which proves it.
annual = diff(total, dims = 1)                  # first row is 1751
@assert all(annual .>= 0) "the column is not a running total"
ayears = years[2:end]
row(y) = y - ayears[1] + 1
id(c)  = findfirst(==(c), countries)
series(c, r) = annual[row.(r), id(c)]

world  = vec(sum(annual, dims = 2)) ./ 1e9      # billion tonnes
recent = vec(mean(annual[row.(2016:2020), :], dims = 1))
pc     = recent ./ pop
@printf("World: %.2f Gt in 1950, %.2f Gt in 2019\n", world[row(1950)], world[row(2019)])

# --- 3. Concentration -------------------------------------------------------------
function gini(x)
    s, n = sort(x), length(x)
    2 * sum((1:n) .* s) / (n * sum(s)) - (n + 1) / n
end
"Smallest number of countries whose emissions reach `share` of the total."
ncover(x, share) = findfirst(>=(share), cumsum(sort(x, rev = true)) ./ sum(x))

g_hist, g_now = gini(total[end, :]), gini(recent)
n50, n80 = ncover(recent, 0.5), ncover(recent, 0.8)
@printf("Gini: %.3f historical, %.3f recent\n", g_hist, g_now)
@printf("%d countries emit half of CO2, %d emit 80%%\n", n50, n80)

# --- 4. Which countries have passed their peak? ---------------------------------
# Five-year averages smooth rounding and the 2020 pandemic dip.
# Past peak = 2015-19 average at least 10% below the highest earlier average.
roll5(x) = [mean(@view x[i-4:i]) for i in 5:length(x)]
struct Peak; name::String; year::Int; fall::Float64; now::Float64; end

big = findall(>=(10e6), recent)                 # emitters of 10+ Mt a year
peaks = map(big) do j
    r = roll5(annual[1:row(2019), j])
    m, i = findmax(r)
    Peak(countries[j], ayears[i + 4] - 2, 100 * (1 - r[end] / m), r[end])  # mid-year
end
past = sort(filter(p -> p.fall >= 10, peaks), by = p -> -p.now)
sharepast = 100 * sum(p.now for p in past) / sum(mean(annual[row.(2015:2019), :], dims = 1))
@printf("Past peak: %d of %d large emitters (%.0f%% of world CO2)\n",
        length(past), length(big), sharepast)
for p in first(past, 10)
    @printf("   %-16s peak around %d, down %.0f%%\n", p.name, p.year, p.fall)
end

# --- 5. Group countries by the shape of their path, 1990-2019 (k-means) ----------
# Each country's path is six 5-year averages divided by its own maximum, so the
# grouping reflects direction of change, not country size.
blocks = [1990:1994, 1995:1999, 2000:2004, 2005:2009, 2010:2014, 2015:2019]
keep = [j for j in 1:ncountry if recent[j] >= 1e6 &&
        all(sum(annual[row.(b), j]) > 0 for b in blocks)]
shapes = reduce(hcat, [[mean(annual[row.(b), j]) for b in blocks] for j in keep])
shapes = shapes ./ maximum(shapes, dims = 1)

d2(a, b) = sum(abs2, a .- b)
function kmeans(X, k; starts = 100, rng = MersenneTwister(2027))
    best, bestlab, bestC = Inf, Int[], zeros(0, 0)
    for _ in 1:starts
        C = X[:, randperm(rng, size(X, 2))[1:k]]
        lab = zeros(Int, size(X, 2))
        while true
            new = [argmin([d2(x, c) for c in eachcol(C)]) for x in eachcol(X)]
            new == lab && break
            lab = new
            for c in 1:k
                any(lab .== c) && (C[:, c] = vec(mean(X[:, lab .== c], dims = 2)))
            end
        end
        cost = sum(d2(X[:, i], C[:, lab[i]]) for i in axes(X, 2))
        cost < best && ((best, bestlab, bestC) = (cost, copy(lab), copy(C)))
    end
    bestlab, bestC
end
function silhouette(X, lab)
    D = [sqrt(d2(a, b)) for a in eachcol(X), b in eachcol(X)]
    mean(eachindex(lab)) do i
        own = count(==(lab[i]), lab)
        own == 1 && return 0.0
        a = sum(D[i, lab .== lab[i]]) / (own - 1)
        b = minimum(mean(D[i, lab .== c]) for c in unique(lab) if c != lab[i])
        (b - a) / max(a, b)
    end
end
sil = Dict(k => silhouette(shapes, kmeans(shapes, k)[1]) for k in 2:6)
println("Silhouette by k: ", join(["$k=$(round(sil[k], digits=3))" for k in 2:6], ", "))
# Two groups score best but mix falling and levelled-off countries. Four groups
# score nearly as well and separate them, so four are reported.
K = 4
lab, C = kmeans(shapes, K)
ord = sortperm(C[end, :] .- C[1, :])            # from falling to rising
lab, C = [findfirst(==(l), ord) for l in lab], C[:, ord]
for c in 1:K
    m = keep[lab .== c]
    @printf("Group %d: %d countries, path %s\n   largest: %s\n", c, length(m),
        join(string.(round.(C[:, c], digits = 2)), " "),
        join(countries[sort(m, by = j -> -recent[j])[1:min(8, end)]], ", "))
end
println("Kenya is in group ", lab[findfirst(==(id("Kenya")), keep)])

# --- 6. Regression: ln(CO2) on ln(population) and ln(area), robust errors ---------
ok = findall(j -> recent[j] > 0 && !isnan(pop[j]) && !isnan(area[j]), 1:ncountry)
y  = log.(recent[ok])
M  = [ones(length(ok)) log.(pop[ok]) log.(area[ok])]
beta = M \ y
e  = y - M * beta
n, p = size(M)
bread = inv(M' * M)
se = sqrt.(diag(bread * (M' * Diagonal(e .^ 2) * M) * bread) .* n ./ (n - p))
r2 = 1 - sum(abs2, e) / sum(abs2, y .- mean(y))
@printf("ln(pop) %.3f (se %.3f), ln(area) %.3f (se %.3f), R2 %.3f, N %d\n",
        beta[2], se[2], beta[3], se[3], r2, n)
kgap = 100 * (1 - exp(e[findfirst(==(id("Kenya")), ok)]))
@printf("Kenya emits %.0f%% less than its size predicts\n", kgap)

# --- 7. Kenya: rolling validation, then a simulated forecast ----------------------
kyears = 1990:2020
k = log.(series("Kenya", kyears))
forecasters = ["No change"   => (h, s) -> h[end],
               "Drift"       => (h, s) -> h[end] + s * mean(diff(h)),
               "Trend line"  => (h, s) -> begin
                    t = [ones(length(h)) 1:length(h)]
                    b = t \ h
                    b[1] + b[2] * (length(h) + s)
                end]
# Stand at each year from 2004 to 2017, forecast 3 years ahead, score the error.
origins = [i for i in eachindex(k) if kyears[i] >= 2004 && i + 3 <= length(k)]
cv = [name => 100 * mean(abs(exp(f(k[1:i], 3) - k[i + 3]) - 1) for i in origins)
      for (name, f) in forecasters]
println("Kenya, error 3 years ahead over $(length(origins)) tests:")
foreach(c -> @printf("   %-11s %.1f%%\n", c.first, c.second), cv)

# Forecast: 20,000 possible futures built from Kenya's own past growth rates.
function simulate(k, H; sims = 20_000, rng = MersenneTwister(2027))
    gr = diff(k)
    paths = zeros(H, sims)
    for s in 1:sims
        mu = mean(rand(rng, gr, length(gr)))    # uncertainty in average growth
        v = k[end]
        for h in 1:H
            v += mu + rand(rng, gr) - mean(gr)  # plus year-to-year shocks
            paths[h, s] = exp(v) / 1e6
        end
    end
    paths
end
paths = simulate(k, 10)
q(p) = [quantile(paths[h, :], p) for h in 1:10]
lo, l50, md, h50, hi = q(0.025), q(0.25), q(0.5), q(0.75), q(0.975)
k2019 = exp(k[end-1]) / 1e6
pabove = 100 * mean(paths[end, :] .> k2019)
@printf("Kenya 2030: median %.1f Mt, 50%% range %.1f-%.1f, 95%% range %.1f-%.1f\n",
        md[end], l50[end], h50[end], lo[end], hi[end])
@printf("Share of futures above the 2019 level: %.0f%%\n", pabove)

# The trend line scored about as well as drift, so show what it implies too.
trend2030 = exp(forecasters[3].second(k, 10)) / 1e6
@printf("Trend line for 2030: %.1f Mt\n", trend2030)

# --- 8. Save tables ------------------------------------------------------------------
quote_(s) = occursin(',', s) ? "\"$s\"" : s
blank(x, d) = isnan(x) ? "" : string(round(x, digits = d))
grp = Dict(zip(keep, lab))
open(joinpath(OUT, "country_results.csv"), "w") do io
    println(io, "country,cumulative_gt,annual_mt_2016_20,tonnes_per_person,path_group")
    for j in sortperm(recent, rev = true)
        println(io, join([quote_(countries[j]), round(total[end, j] / 1e9, digits = 4),
            round(recent[j] / 1e6, digits = 3), blank(pc[j], 3), get(grp, j, "")], ","))
    end
end
open(joinpath(OUT, "peaks.csv"), "w") do io
    println(io, "country,peak_mid_year,percent_below_peak,annual_mt_2015_19,past_peak")
    for p in sort(peaks, by = p -> -p.now)
        println(io, join([quote_(p.name), p.year, round(p.fall, digits = 1),
            round(p.now / 1e6, digits = 2), p.fall >= 10 ? "yes" : "no"], ","))
    end
end

include(joinpath(HERE, "report.jl"))            # charts and report.html
