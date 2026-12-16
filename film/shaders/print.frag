#version 330
in vec2 uv;
out vec4 color;
#include "lettering.glsl"
uniform sampler2D composite, halation;
uniform float t,fade;
uniform vec2 resolution;
uniform vec3 penHead;
uniform int darkBrush;

float luma(vec3 c) { return dot(vec3(.2126,.7152,.0722),c); }
float noise(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * vec3(.1031,.11369,.13787));
    q += dot(q, q.yzx + 19.19);
    return fract((q.x+q.y)*q.z);
}

vec3 diffusion(float lod) {
    // Offset four filtered samples to suppress the grid of large mip levels.
    vec2 radius=vec2(1.02*exp2(lod))/resolution;
    vec2 edge=radius*vec2(1.,-1.);
    return .25*(textureLod(halation,uv+radius,lod).rgb
               +textureLod(halation,uv-radius,lod).rgb
               +textureLod(halation,uv+edge,lod).rgb
               +textureLod(halation,uv-edge,lod).rgb);
}

vec3 develop(vec3 c) {
    vec2 delta = 1.25/resolution;
    vec3 nearby = texture(composite,uv+delta.xy).rgb
                + texture(composite,uv-delta.xy).rgb
                + texture(composite,uv+vec2(delta.x,-delta.y)).rgb
                + texture(composite,uv+vec2(-delta.x,delta.y)).rgb;
    // Preserve the fine engravings without outlining glints in the sky.
    c += .226 * clamp(c-nearby*.25, -(.002+.17*c), vec3(.054));
    vec3 small = textureLod(halation,uv,1.3).rgb;
    vec3 large = diffusion(3.24);
    vec3 haze = diffusion(5.34);
    c += .051*small + vec3(.089,.056,.045)*large + .072*haze;
    float y = luma(c);
    c = mix(vec3(y),c,1.074-.13*smoothstep(.57,1.5,y));
    c *= 1.02+smoothstep(.05,.42,y)*.078;
    vec2 p = (uv-.5)*vec2(1.23,1.);
    c *= 1.03-.355*dot(p,p);
    vec3 shoulder = max(c-.65,0.);
    c = min(c,.65) + .35*(1.-exp(-shoulder/.35));
    c = pow(max(c,0.),vec3(.458));
    c = c*(1.055-.034*c)+vec3(-.014,-.012,-.004);
    return clamp(c,vec3(.012,.018,.028),vec3(1.));
}

float blurSpot(float x) { return exp(-x*x); }

vec3 spark(vec2 offset) {
    float radius=dot(offset,offset);
    float core=1.64*exp(-radius/5.3);
    float haze=.392*exp(-radius/88.)+.082*exp(-radius/851.);
    float ray=blurSpot(offset.x/23.)*blurSpot(offset.y/.89);
    float spike=blurSpot(offset.x/.89)*blurSpot(offset.y/8.);
    return vec3(core+.34*ray+.235*spike+haze);
}

// Two signals chase one another around the title. The starlight at the
// front of the orbit only gradually exposes the rest of the curve.
vec3 frontispiece(vec3 c,vec2 px) {
    float age=textTime.x;
    float phase=age/(age+textTime.y);
    float tilt=-.098+.047*phase;
    mat2 plane=mat2(cos(tilt),sin(tilt),-sin(tilt),cos(tilt));
    vec2 p=transpose(plane)*(px-textBox.xy+vec2(0.,54.));
    vec2 axes=vec2(674.,114.);
    vec2 n=p/axes;
    float r=length(n);
    if(abs(r-1.)>.46) return c;
    float distance=(r-1.)*r/max(.0001,length(n/axes));
    float bright=smoothstep(.03,1.51,age)*smoothstep(.0,1.54,textTime.y);
    float polar=atan(n.y,n.x);
    float trace=3.12-5.01*smoothstep(-.4,10.43,age);
    float width=mod(polar-trace+6.2831853,6.2831853);
    float echo=mod(width+3.141593,6.2831853);
    float trail=min(width,echo);
    float draw=smoothstep(.0,.11,4.28*phase-trail);
    float fiber=blurSpot(distance/1.03)+.146*blurSpot(distance/3.37);
    float taper=.17+.83*exp(-1.59*trail);
    vec3 blue=vec3(.439,.783,1.);
    vec3 gold=vec3(1.,.648,.344);
    vec3 tint=width<echo?gold:blue;
    vec2 star=axes*vec2(cos(trace),sin(trace));
    vec3 caustic=.224*tint*fiber*taper*draw;
    caustic+=spark(plane*(p-star))*gold+spark(plane*(p+star))*blue*.716;
    return c+caustic*bright;
}

vec3 exposeLetters(vec3 scene) {
    bool title=textStyle==2;
    bool hand=textStyle==3;
    float age=textTime.x;
    float left=textTime.y;
    vec2 px=uv*page;
    if(title) scene=frontispiece(scene,px);
    vec2 local=transpose(angleOfType())*(px-textBox.xy);
    vec2 q=local/textBox.zw+.5;
    float row=smoothstep(0.,.354,age)*smoothstep(.0,letterFade(),left);
    float lit=luma(scene);
    // Bring a broad stop of density under the ink in bright setups.
    // Avoid tracing a black contour around individual brush hairs.
    if(!title) {
        vec2 field=local/(.48*textBox.zw+vec2(36.,51.));
        float cloud=exp(-1.05*dot(field,field));
        float width=hand?.34:.297;
        if(darkBrush==1) scene=mix(scene,vec3(1.,.952,.873),.141*cloud*row);
        else scene*=1.-width*row*cloud*smoothstep(.137,.814,lit);
    }
    if(any(greaterThan(abs(q-.5),vec2(.5)))) return scene;
    float lod=clamp(log2(2160./resolution.y),0.,3.);
    vec4 ink=textureLod(captions,q,lod);
    float delta=age-penTime(q,ink.a);
    float speed=title?1.51:hand?.049:min(.43,(age+left)*.197);
    float reveal=smoothstep(0.,speed,delta);
    float gone=smoothstep(.0,letterFade(),left);
    if(!hand && !title) {
        // Transition the ink and its dust separately. The typeset strokes
        // retain exactly the same sampling coordinates over their lifetime.
        float along=textStyle==1?q.y:q.x;
        gone=smoothstep(.0,letterFade(),left-.128*(1.-along));
    }
    float a=gone*reveal;
    float echo=hand?smoothstep(0.,.283,age):reveal;
    float density=echo*gone;
    float dim=mix(.417,1.,smoothstep(.131,.797,lit));
    float shadow=min(.873,ink.g*.676+ink.b*1.163);
    if(hand) density=gone*smoothstep(-.019,.045,delta);
    vec3 tint=inkTone(q,ink.a);
    if(darkBrush==1) {
        vec3 paper=mix(vec3(.943,.975,1.),vec3(1.,.926,.779),ink.a);
        scene=mix(scene,paper,shadow*density*(1.-.54*lit));
        tint=mix(vec3(.058,.096,.167),vec3(.39,.096,.09),ink.a);
    } else {
        scene=mix(scene,vec3(.035,.044,.08),dim*shadow*density);
    }
    float shimmer=blurSpot((delta-(title?1.37:hand?.03:.322))/(title?.72:hand?.062:.175));
    float sparkLight=.084*shimmer;
    if(title) sparkLight+=.106*blurSpot((q.x-.154*age+.248)/.144);
    if(!hand) sparkLight+=.046*ink.a*blurSpot((q.y+.59*q.x-.328*age)/.213);
    vec3 fire=tint*tint;
    scene+=fire*(.126*ink.b+ink.g*.164)*shimmer*density*(1.-lit);
    float glass=hand?1.-gone:1.-a;
    float coverage=mix(ink.r,ink.g,.81*glass);
    scene=mix(scene,tint+fire*sparkLight,clamp(coverage*a*1.075,0.,1.));
    if(hand && penHead.z>0.) {
        vec2 nib=penHead.xy-.5*textBox.zw;
        scene+=spark(local-nib)*fire*(.77*penHead.z);
    }
    return scene;
}

void main() {
    vec3 c = develop(texture(composite,uv).rgb);
    if (textStyle >= 0) c = exposeLetters(c);
    vec2 px = gl_FragCoord.xy+vec2(127.1,29.17)*mod(floor(t*24.),157.);
    float grain = noise(px)+noise(px+73.2)-1.;
    c += (.004+.012*sqrt(max(0.,luma(c)))*(1.-luma(c)))*grain;
    color = vec4(clamp(c*fade,0.,1.),1.);
}
