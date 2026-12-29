// typst compile matrices-3880.typ --font-path <Fira Sans directory>
#set page(width: 778pt, height: 428pt, margin: 0pt, fill: white)
#set text(font: "Fira Sans", fill: rgb("152d43"))
#let ink = rgb("152d43")
#let sub = rgb("4c6374")
#let blue = rgb("245596")
#let green = rgb("008574")
#let orange = rgb("d3531c")
#let grid = rgb("afc2d0")
#let D = (
  (5,22,30,16,25,0,3,17), (0,0,0,0,27,19,30,30), (19,6,17,22,0,5,5,0),
  (13,0,8,13,22,27,30,25), (19,19,30,30,8,0,0,0), (0,17,17,3,30,5,16,30),
)
#let at(x,y,b) = place(top+left, dx:x*1pt, dy:y*1pt, b)
#let label(x,y,t,n:20,c:ink,w:450,a:center) = place(a+horizon, dx:(x - (if a==left {0} else if a==right {778} else {389}))*1pt, dy:(y - 214)*1pt, text(size:n*1pt,weight:w,fill:c,t))
#let seg(x,y,u,v,c,w) = at(x,y,line(end:((u - x)*1pt,(v - y)*1pt),stroke:c+w*1pt))
#let panel(x,y,b,h,col,r:0,st:none) = at(x,y,rect(width:b*1pt,height:h*1pt,fill:col,radius:r*1pt,stroke:st))
#let section(t) = calc.min(2,calc.floor(t/32))
#let mat(x,y,h) = {
  let s = 3.4
  let b = 97*s
  label(x+b/2,y - 54, if h==0 {[$Phi_X quad (97 times 97)$]} else {[$Phi_Z quad (97 times 97)$]},n:25,w:600)
  for j in range(3) {
    let u = s*32*j
    let width = s*if j==2 {33} else {32}
    label(x+u+width/2,y - 19,str(j),n:17,c:sub,w:500)
    label(x - 20,y+u+width/2,str(j),n:17,c:sub,w:500)
    panel(x+u,y+u,width,width,rgb("edf3fa"))
    if j < 2 {panel(x+u,y+u+32*s,width,if j==0 {width} else {33*s},rgb("ebf8f4"))}
  }
  panel(x+64*s,y,s*33,s*32,rgb("fff0e5"))
  let ds = D.slice(h*3,h*3+3).flatten().dedup()
  for q in range(97) {
    for d in ds {
      let v = calc.rem(q+d,97)
      let col = if v < q {orange} else if section(q)==section(v) {blue} else {green}
      panel(x+s*q+0.22,y+s*v+0.22,s - 0.44,s - 0.44,col)
    }
  }
  for z in (0,32,64,97) {
    seg(x+s*z,y,x+s*z,y+b,grid,1)
    seg(x,y+s*z,x+b,y+s*z,grid,1)
  }
}
#mat(43,80,0)
#mat(432,80,1)
