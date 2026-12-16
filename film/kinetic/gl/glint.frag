#version 330
in vec2 xy;
in vec4 light;
out vec4 color;
void main(){
    float r=length(xy);
    if(r>1.82 || abs(xy.y)>1.)discard;
    float coc=.042+light.a;
    float flare=.147*exp(-6.41*r*r)+.627*exp(-84.*r*r);
    float peak=exp(-r*r/(coc*coc))*.126/coc;
    float ray=exp(-xy.y*xy.y/.00019-xy.x*xy.x/1.38)*.149;
    float spike=exp(-xy.x*xy.x/.000091-xy.y*xy.y/.091)*.103;
    color=vec4(light.rgb*(flare+peak+(ray+spike)/(1.+11.*light.a))*(1.-smoothstep(1.1,1.81,r)),.0);
}
