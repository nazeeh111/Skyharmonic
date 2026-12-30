// Render the checked vector chart as a social preview. No browser, uploads or external fonts.
"use strict"
const {readFileSync,writeFileSync}=require("node:fs")
const {createCanvas,GlobalFonts,loadImage}=require(process.env.SKY_TEST_CANVAS||"@napi-rs/canvas")
const assert=require("node:assert/strict")
async function render(name){
  const file="docs/assets/"+name+".svg",dest="docs/assets/"+name+".png"
  assert(["--write","--check"].includes(process.argv[2]))
  GlobalFonts.registerFromPath("web/assets/PublicSans.ttf","Public Sans")
  const src=readFileSync(file)
  assert(!/href=|<image|<script|<foreignObject|@import|url\(/i.test(src.toString()))
  const chart=await loadImage(src)
  assert(chart.width===1200&&chart.height===630)
  const canvas=createCanvas(chart.width,chart.height)
  canvas.getContext("2d").drawImage(chart,0,0)
  const png=canvas.toBuffer("image/png")
  assert(png.length>12000&&png.length<800000)
  if(process.argv[2]==="--write")writeFileSync(dest,png)
  else assert(png.equals(readFileSync(dest)),"Raster differs. Check fonts and renderer before replacing it.")
  console.log("Checked benchmark card",name,chart.width,chart.height,png.length)
}
async function run(){
  for(const name of ["benchmarks","clock-check"])await render(name)
}
run().catch(e=>{console.error(e.message);process.exitCode=1})
