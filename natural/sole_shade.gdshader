shader_type canvas_item;
render_mode unshaded;
uniform vec3 heights;
varying vec2 sole;
void vertex(){
    sole=VERTEX;
}
void fragment(){
    float r=length(sole);
    // Clamp the height query to the underside, even outside the contact ring.
    float h=max(0.,heights.x+dot(heights.yz,sole/max(1.,r)));
    float tight=(1.-smoothstep(1.02,1.91+h*2.,r))*exp(-h/.045);
    float soft=exp(-.37*r*r/(1.+h*4.)-h/.13)*(1.-smoothstep(2.4,3.2,r));
    COLOR=vec4(.045,.032,.024,.46*tight+.43*soft);
}
