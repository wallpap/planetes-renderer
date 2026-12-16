uniform sampler2D continents,weather;
uniform vec4 planet;       // centre and radius in world units
uniform vec2 bearing;      // longitude and axial inclination
uniform vec3 solarVector;

vec3 earthSurface(vec3 n,vec3 v,vec3 key) {
    float toSun=dot(n,key);
    float facing=sat(dot(n,v));
    float directLight=pow(max(0.,toSun),.633);
    float edge=pow(1.-facing,1.927);
    vec3 globe=n;
    globe.yz=spin(-bearing.y)*globe.yz;
    globe.xz=spin(-bearing.x)*globe.xz;
    vec2 coord=spherical(globe);
    vec4 atlas=textureLod(continents,coord,.174+edge*1.21);
    float water=1.-smoothstep(.004,.069,atlas.g-atlas.b+.09*atlas.r);
    float pole=smoothstep(.838,.993,abs(globe.y));
    float relief=fbm(192.*globe.xz);
    float grit=mix(fbm(866.*coord),relief,pole);
    vec3 seaColor=mix(vec3(.001,.007,.038),vec3(.006,.109,.371),.09+.483*grit);
    vec3 landscape=.883*atlas.rgb+vec3(.047,.128,.172);
    vec3 terrain=mix(landscape*landscape,seaColor,water);
    // Winds translate the atmosphere relative to the solid surface.
    vec2 here=coord+vec2(-.000324*t,.000043*t);
    float lod=.137+.967*edge;
    vec3 clouds=textureLod(weather,here,lod).rgb;
    vec2 east=vec2(.000371,.0);
    float sx=textureLod(weather,here+east,lod).r-textureLod(weather,here-east,lod).r;
    float sy=textureLod(weather,here+east.yx,lod).r-textureLod(weather,here-east.yx,lod).r;
    float strands=textureLod(weather,here*vec2(2.,1.137)+vec2(.156,.023),lod+.37).g;
    float coverage=sat(.684*clouds.g+.379*clouds.b+.21*strands-.064);
    float crystal=.466*relief+.537*fbm(26.*globe.xz+vec2(.131*t,.0));
    coverage=mix(coverage,smoothstep(.249,.803,crystal),pole);
    sx*=1.-pole;
    sy*=1.-pole;
    coverage*=.797+.357*grit;
    float skyShadow=textureLod(weather,here+.00131*key.xy,lod).b;
    terrain*=1.-.61*mix(skyShadow,crystal,pole);
    float wave=pow(max(0.,dot(n,normalize(v+key))),104.)*water;
    vec3 day=terrain*(.318+directLight)*vec3(.687,1.016,1.516);
    day+=vec3(1.08,.663,.327)*wave*1.499;
    float slope=.58*(key.x*sx-key.y*sy)+.067*grit;
    vec3 snow=mix(vec3(.089,.187,.413),vec3(1.181,1.137,1.039),.143+directLight);
    vec3 white=snow*(.374+directLight+slope);
    day=mix(day,white,sat(coverage));
    vec3 night=vec3(.00053,.00217,.0089)+terrain*vec3(.009,.028,.053);
    float sparkle=atlas.a+.581*textureLod(continents,coord,2.66+edge).a;
    night+=vec3(1.09,.493,.161)*sparkle*(1.-coverage*.76);
    night+=vec3(.003,.009,.027)*coverage;
    float terminator=smoothstep(-.093,.117,toSun);
    vec3 c=mix(night,day,terminator);
    c+=vec3(1.22,.31,.037)*glow((toSun-.013)/.076)*(.015+.218*coverage);
    c=mix(c,vec3(.052,.193,.659),edge*(.071+.733*terminator));
    c+=vec3(.081,.284,.833)*edge*edge*(.43+terminator);
    return c;
}

vec3 blueMarble(vec3 c,vec3 dir,inout float depth) {
    vec3 start=(eye-planet.xyz)/planet.w;
    float forward=-dot(dir,start);
    if(forward<=0.)return c;
    vec3 key=normalize(solarVector);
    vec3 axis=start+forward*dir;
    float miss=length(axis);
    float aa=clamp(.736*forward/(focal*resolution.y),.000061,.031);
    float delta=miss-1.;
    if(delta<aa) {
        float travel=forward-sqrt(max(.0,1.-miss*miss));
        vec3 n=normalize(start+travel*dir);
        vec3 land=earthSurface(n,-dir,key);
        c=mix(c,land,invstep(-aa,aa,delta));
        depth=min(depth,travel*planet.w*dot(dir,camera[2]));
    }
    float light=.063+.937*smoothstep(-.327,.781,dot(axis,key));
    float width=max(.0021,aa);
    float layer=glow(delta/(width+.0014))+.49*glow(delta/.0094)+.21*glow(delta/.027);
    float extinction=exp(-max(.0,delta)*24.)*smoothstep(-.061,.0,delta);
    c+=vec3(.131,.418,1.19)*light*(layer+.12*extinction);
    float solarAngle=length(key-dir);
    float glint=glow(solarAngle/.19)*smoothstep(-.162,-.076,delta);
    c+=vec3(1.71,.681,.256)*glint*.417;
    c+=vec3(1.,.531,.245)*glow(solarAngle/.047)*4.*smoothstep(-.03,.017,delta);
    return c;
}
