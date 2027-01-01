# =============================================================================
# report.jl - draws the charts and writes results/report.html
# Called at the end of co2_analysis.jl. Charts are plain SVG, drawn in Julia.
# =============================================================================
const BLUE = "#257de0"
const INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
esc(s) = replace(s, "&" => "&amp;", "<" => "&lt;")
f1(x) = @sprintf("%.1f", x)
tick(t) = t == round(t) ? string(round(Int, t)) : string(t)

txt(x, y, s; a = "start", c = INK, w = "400", z = 13) =
    "<text x='$(f1(x))' y='$(f1(y))' text-anchor='$a' fill='$c' font-weight='$w' font-size='$z'>$(esc(s))</text>"
svg(w, h, label, body) =
    "<div class='t'><svg class='$(w > 500 ? "wide" : "")' viewBox='0 0 $w $h' role='img' aria-label='$(esc(label))'>$(join(body))</svg></div>"

"Axes for a line chart. Returns the drawing plus functions mapping data to pixels."
function frame(W, H, xr, yr, xt, yt; l = 48, r = 110, t = 14, b = 30, xf = string)
    X(v) = l + (v - xr[1]) / (xr[2] - xr[1]) * (W - l - r)
    Y(v) = H - b - (v - yr[1]) / (yr[2] - yr[1]) * (H - t - b)
    o = String[]
    for v in yt
        push!(o, "<line x1='$l' x2='$(W-r)' y1='$(f1(Y(v)))' y2='$(f1(Y(v)))' stroke='$GRID'/>")
        push!(o, txt(l - 8, Y(v) + 4, tick(v), a = "end", c = MUTED))
    end
    foreach(v -> push!(o, txt(X(v), H - 8, xf(v), a = "middle", c = MUTED)), xt)
    return o, X, Y
end
pts(X, Y, xs, ys) = join(["$(f1(X(a))),$(f1(Y(b)))" for (a, b) in zip(xs, ys)], " ")
dots(X, Y, xs, ys, f) = join(["<circle cx='$(f1(X(a)))' cy='$(f1(Y(b)))' r='8' fill='transparent'><title>$(esc(f(a, b)))</title></circle>" for (a, b) in zip(xs, ys)])
line(X, Y, xs, ys, c; dash = "") =
    "<polyline points='$(pts(X, Y, xs, ys))' fill='none' stroke='$c' stroke-width='2' stroke-linejoin='round' stroke-dasharray='$dash'/>"

# Chart 1: world
yrs = 1850:2020
w = world[row.(yrs)]
o, X, Y = frame(760, 300, (1850, 2020), (0, 40), 1850:25:2000, 0:10:40, r = 100)
push!(o, line(X, Y, yrs, w, BLUE), dots(X, Y, yrs, w, (a, b) -> "$a: $(f1(b)) billion tonnes"))
push!(o, txt(X(2020) + 8, Y(w[end]) + 4, "2020: $(f1(w[end]))"))
chart1 = svg(760, 300, "World annual CO2 emissions, 1850 to 2020", o)

# Chart 2: countries below their peak
top = past[1:12]
H = 30 * length(top) + 34
o = String[]
xs(v) = 190 + v / 80 * 480
for v in 0:20:80
    push!(o, "<line x1='$(xs(v))' x2='$(xs(v))' y1='0' y2='$(H-28)' stroke='$GRID'/>",
          txt(xs(v), H - 8, "$v%", a = "middle", c = MUTED))
end
for (i, p) in enumerate(top)
    yy = 30 * (i - 1) + 5
    push!(o, txt(180, yy + 14, p.name, a = "end"),
        "<rect x='190' y='$yy' width='$(f1(xs(p.fall) - 190))' height='18' rx='3' fill='$BLUE'><title>$(esc(p.name)): $(f1(p.fall))% below its peak around $(p.year)</title></rect>",
        txt(xs(p.fall) + 6, yy + 14, "$(round(Int, p.fall))% since about $(p.year)", c = MUTED))
end
chart2 = svg(760, H, "How far large emitters have fallen from their peak", o)

# Chart 3: path groups, one small panel each
# Groups are ordered from falling to rising; names describe their average path.
const GNAMES = ["Fell after 1990", "Levelled off", "Steady growth", "Fast growth"]
mids = [1992, 1997, 2002, 2007, 2012, 2017]
panels = map(1:K) do c
    m = keep[lab .== c]
    o, X, Y = frame(360, 200, (1990, 2019), (0, 1), [1992, 2002, 2012], 0:0.5:1, l = 36, r = 14)
    for i in findall(==(c), lab)
        push!(o, "<polyline points='$(pts(X, Y, mids, shapes[:, i]))' fill='none' stroke='#bbbbbb' stroke-width='1' opacity='0.5'/>")
    end
    push!(o, line(X, Y, mids, C[:, c], BLUE), dots(X, Y, mids, C[:, c], (a, b) -> "$(a-2)-$(a+2): $(round(b, digits=2)) of maximum"))
    big5 = join(countries[sort(m, by = j -> -recent[j])[1:min(6, end)]], ", ")
    "<div><h3>$(GNAMES[c]) ($(length(m)) countries)</h3><p class='s'>$(esc(big5))</p>$(svg(360, 200, GNAMES[c], o))</div>"
end

# Chart 4: Kenya
fy = 2020:2030
top4 = ceil(hi[end] / 10) * 10
o, X, Y = frame(760, 320, (1990, 2030), (0, top4), 1990:5:2030, 0:10:top4, r = 120)
base = exp(k[end]) / 1e6
band(a, b, op) = "<polygon points='$(pts(X, Y, fy, [base; a])) $(pts(X, Y, reverse(fy), reverse([base; b])))' fill='$BLUE' opacity='$op'/>"
ka = exp.(k) ./ 1e6
push!(o, band(lo, hi, 0.13), band(l50, h50, 0.22), line(X, Y, kyears, ka, BLUE),
      line(X, Y, fy, [base; md], BLUE, dash = "6 4"),
      dots(X, Y, kyears, ka, (a, b) -> "$a: $(f1(b)) million tonnes"),
      dots(X, Y, fy[2:end], md, (a, b) -> "$a median: $(f1(b)) million tonnes"),
      txt(X(2030) + 8, Y(md[end]) + 4, "Median $(f1(md[end]))"),
      txt(X(2030) + 8, Y(hi[end]) + 4, "95%: $(f1(hi[end]))", c = MUTED),
      txt(X(2030) + 8, Y(lo[end]) + 4, "95%: $(f1(lo[end]))", c = MUTED))
chart4 = svg(760, 320, "Kenya annual CO2 with simulated futures to 2030", o)

table(head, rows) = "<div class='t'><table><tr>" * join("<th>$h</th>" for h in head) * "</tr>" *
    join("<tr>" * join("<td>$(esc(string(c)))</td>" for c in r) * "</tr>" for r in rows) * "</table></div>"
ea = ["Kenya", "Ethiopia", "Tanzania", "Uganda", "Rwanda"]
ekg(c) = (s = series(c, [2000, 2019]); 100 * ((s[2] / s[1])^(1 / 19) - 1))
inkeep(c) = (i = findfirst(==(id(c)), keep); i === nothing ? "too small" : GNAMES[lab[i]])

html = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>CO2 emissions analysed in Julia</title><style>
body{font:16px/1.6 system-ui,sans-serif;color:$INK;background:#fff;max-width:800px;margin:0 auto;padding:32px 20px}
h1{font-size:28px;line-height:1.25;margin:0 0 8px}h2{font-size:20px;margin:40px 0 8px}h3{font-size:15px;margin:0}
p{text-align:justify;margin:0 0 12px}.s{color:$MUTED;font-size:13px;text-align:left;margin:0 0 4px}
svg{width:100%;height:auto;font-family:system-ui,sans-serif}
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:24px 20px}
.t{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0 16px}
th,td{text-align:left;padding:6px 10px;border-bottom:1px solid $GRID}th{color:$MUTED;font-weight:600}
li{margin-bottom:6px}@media(max-width:600px){svg.wide{min-width:640px}}</style></head><body>
<h1>CO2 emissions by country, analysed in Julia</h1>
<p class="s">$ncountry countries and territories, 1750 to 2020. Generated by co2_analysis.jl with Julia $VERSION.</p>
<p>The source column is a running total since 1750, so the script first takes yearly differences to get annual emissions. Every result below uses those annual figures.</p>

<h2>World emissions</h2><p class="s">Billion tonnes of CO2 a year</p>$chart1
<p>World emissions rose from $(f1(world[row(1950)])) billion tonnes in 1950 to $(f1(world[row(2019)])) billion in 2019. They are highly concentrated: $n50 countries emit half of the world’s CO2 and $n80 emit 80% of it (2016–2020 average). Some small bumps in the line come from rounding in the source file.</p>

<h2>Some large emitters are past their peak</h2><p class="s">Fall from the highest five-year average to 2015–2019, for the 12 largest emitters at least 10% below their peak</p>$chart2
<p>Of the $(length(big)) countries emitting at least 10 million tonnes a year, $(length(past)) are at least 10% below their peak. Together they produce $(round(Int, sharepast))% of world CO2. A fall is not always climate progress: Ukraine and Russia fell with the collapse of Soviet industry, and some countries have moved manufacturing abroad.</p>

<h2>Four kinds of emissions path</h2><p class="s">Five-year averages as a share of each country’s own maximum, 1990–2019. Blue is the group average; grey lines are countries.</p>
<div class="g">$(join(panels))</div>
<p>The groups come from k-means clustering of $(length(keep)) countries emitting at least 1 million tonnes a year. They reflect the direction of change, not size. Two groups fit slightly better statistically (silhouette $(round(sil[2], digits=2)) against $(round(sil[4], digits=2))), but four are easier to interpret. Boundaries between groups are soft.</p>

<h2>What size explains</h2>
<p>Across $n countries, 10% more people goes with about $(round(Int, 100*(1.1^beta[2]-1)))% more CO2. Land area adds nothing once population is known. Population and area together explain $(round(Int, 100r2))% of the variation. Kenya emits about $(round(Int, kgap))% less than its size predicts.</p>
$(table(["Variable", "Coefficient", "Robust standard error"], [["Log population", @sprintf("%.3f", beta[2]), @sprintf("%.3f", se[2])], ["Log land area", @sprintf("%.3f", beta[3]), @sprintf("%.3f", se[3])]]))

<h2>East Africa</h2>
$(table(["Country", "Million tonnes a year, 2016–20", "Tonnes per person", "Growth a year, 2000–2019", "Path"], [[c, f1(recent[id(c)]/1e6), @sprintf("%.2f", pc[id(c)]), f1(ekg(c)) * "%", inkeep(c)] for c in ea]))

<p>“Path” is the group from the section above. It describes the whole period since 1990, so Kenya counts as fast growth even though 2000 was a local peak and its growth measured from that year looks modest.</p>

<h2>Where Kenya may be heading</h2><p class="s">Million tonnes of CO2 a year. Dashed line: median of 20,000 simulated futures. Dark band: middle 50%. Light band: 95%.</p>$chart4
<p>The median forecast for 2030 is $(f1(md[end])) million tonnes, with a 95% range of $(f1(lo[end])) to $(f1(hi[end])). About $(round(Int, pabove))% of simulated futures end above the 2019 level of $(f1(k2019)). The simulation repeats Kenya’s own past growth and knows nothing about future policy, prices or geothermal and solar expansion.</p>
$(table(["Method", "Average error, 3 years ahead"], [[c.first, f1(c.second) * "%"] for c in cv]))
<p>Each method was tested $(length(origins)) times, standing at each year from 2004 to 2017. Drift and the trend line perform about equally, and both beat assuming no change. The trend line would give $(f1(trend2030)) million tonnes in 2030.</p>

<h2>Limits</h2><ul>
<li>Population is for 2022 only, so per-person values suit recent years, not history.</li>
<li>Totals above 100 billion tonnes are rounded to the nearest billion, which makes single years for the United States, China and Russia unreliable. Averages are used instead.</li>
<li>There is no income, energy or sector data, so these results describe patterns and do not show causes.</li></ul>
</body></html>"""
write(joinpath(OUT, "report.html"), html)
println("Saved: ", joinpath(OUT, "report.html"))
