#version 330
#include "lens.glsl"
#include "dome.glsl"
uniform sampler3D waves;
uniform sampler2D reflection;
in vec2 uv;
out vec4 film;

vec3 curtains(vec3 v) {
    if(v.y<.012) return vec3(.0);
    // Integrate light emitted at successively greater altitudes. Rays of the
    // same magnetic field strength share the same footpoint on the oval.
    vec3 sum=vec3(0.);
    float jitter=hash(gl_FragCoord.xy);
    for(int i=0;i<39;i++) {
        float h=(float(i)+jitter)/39.;
        float distance=(.79+h*.71)/v.y;
        vec2 location=eye.xz*.026+v.xz*distance;
        float x=location.x+.076*elapsed;
        float field=location.y+3.761+.547*sin(.763*x+.317*elapsed)
                    +.414*sin(2.201*x+.686*elapsed)+.126*sin(5.714*x+.81*elapsed);
        field+=.286*(noise(vec2(x*3.317,.271*t))-.5);
        float near=glow(field/.311)+.26*glow(field/.717);
        float back=glow((field+3.69+.66*cos(1.379*x+.782*t))/.61);
        float glowLine=near+.492*back;
        float flux=.33+.37*noise(vec2(x*173.,.41*t))+.672*noise(vec2(x*19.,.38*t));
        float spectrum=pow(h,.631);
        vec3 low=mix(vec3(.003,.827,.439),vec3(.003,.67,1.31),.386+.322*sin(x+elapsed*.17));
        vec3 c=mix(low,vec3(.329,.067,.831),spectrum);
        c+=vec3(.074,.146,.077)*glow((h-.061)/.033);
        float falloff=exp(-3.13*h)*smoothstep(.0,.076,h);
        sum+=c*falloff*glowLine*flux*(.112+.061*sound.g);
    }
    return sum;
}

void main(){
    vec3 d=ray(uv);
    vec3 up=vec3(d.x,abs(d.y),d.z);
    float depth=1820.;
    vec3 c=night(up,1.31,.169)*1.678+vec3(.001,.003,.0147);
    float fjord=.017*fbm(27.*up.xz)+.024*fbm(5.*up.xz)+.012;
    float coast=smoothstep(fjord-.00081,fjord+.00081,up.y);
    c+=vec3(.027,.086,.26)*glow(up.y/.121)+curtains(up);
    c+=vec3(.116,.334,.683)*glow((up.y-fjord)/.014);
    c=mix(vec3(.004,.013,.033),c,coast);
    if(d.y<-.0001) {
        float dist=-eye.y/d.y;
        vec3 p=eye+d*dist;
        depth=min(depth,dist*dot(camera[2],d));
        float lod=clamp(log2(dist*.059),.0,4.91);
        vec4 surface=textureLod(waves,vec3(p.xz*.107,t*.071),lod);
        c*=vec3(.27,.499,.62)*(.912+.213*surface.z)+.063*surface.w;
        c+=vec3(.036,.177,.186)*smoothstep(2.6,3.47,surface.w);
        vec4 twin=textureLod(reflection,uv,1.4);
        c=c*(1.-twin.a*.633)+twin.rgb*.439;
    }
    gl_FragDepth=clipDepth(depth);
    film=vec4(c,depth);
}
