shader_type canvas_item;
render_mode unshaded;
uniform vec3 heights;
varying vec2 sole;
void vertex(){
    sole=VERTEX;
}
void fragment(){
    float r=COLOR.a*3.2;
    // Clamp the height query to the underside, even outside the contact ring.
    float h=max(0.,heights.x+dot(heights.yz,sole/max(1.,r)));
    float tight=(1.-smoothstep(1.02,1.91+h*2.,r))*exp(-h/.016);
    float soft=exp(-.37*r*r/(1.+h*14.)-h/.054)*(1.-smoothstep(2.4,3.2,r));
    COLOR=vec4(.045,.032,.024,.46*tight+.32*soft);
}
