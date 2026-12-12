version 17.0
clear all
set more off

* 使用方法：先将工作目录切换到一个独立的教学目录，再运行本文件。
* 可选参数为输出目录；不传参数时写入当前工作目录下 stata-output。
* 示例：do "code/stata-auto-demo.do" "stata-output"
* 本轮仅完成静态依赖审查；未在 Stata 引擎执行。
args outdir
if `"`outdir'"' == "" local outdir "stata-output"
capture mkdir `"`outdir'"'

* 重新运行会更新指定输出目录中的同名教学结果，不会写回原始数据。
capture log close mcpdemo
log using `"`outdir'/auto-demo.log"', text replace name(mcpdemo)
about
display "Working directory: `c(pwd)'"
display "Data source: Stata bundled auto.dta; regression uses price mpg weight"

sysuse "auto.dta", clear
assert _N == 74
describe price mpg weight
summarize price mpg weight

* 保存模型规定的样本规则，检验这三个变量无缺失。
assert !missing(price, mpg, weight)
regress price mpg weight
assert e(N) == 74

* 系数来自 Stata 的 e(b)，标准误来自默认同方差协方差估计。
* 不把 Python 独立计算出的参考值写入这些结果文件。
estimates save `"`outdir'/auto-ols.ster"', replace
generate byte estimation_sample = e(sample)
predict double fitted_price if estimation_sample, xb
predict double residual if estimation_sample, residuals

* 输出一行一个系数的 CSV，便于独立对照和人工查看。
tempname btab
file open `btab' using `"`outdir'/auto-coefficients.csv"', write text replace
file write `btab' "term,b,se_ols" _n
foreach term in mpg weight _cons {
    file write `btab' "`term'," %21.12g (_b[`term']) "," ///
        %21.12g (_se[`term']) _n
}
file close `btab'

tempname mtab
file open `mtab' using `"`outdir'/auto-metrics.csv"', write text replace
file write `mtab' "metric,value" _n
file write `mtab' "N," %10.0f (e(N)) _n
file write `mtab' "df_r," %10.0f (e(df_r)) _n
file write `mtab' "r2," %21.12g (e(r2)) _n
file close `mtab'

* 留下逐行的估计样本、拟合值和残差，避免只保留聊天摘要。
export delimited make price mpg weight estimation_sample ///
    fitted_price residual using `"`outdir'/auto-analysis.csv"', replace

* 此标记只有程序走到末尾才会写入日志；仍须检查上面的数值与输出文件。
display "MCP_STATA_DEMO_COMPLETE"
log close mcpdemo
