"""Rebuild worked-example SVGs with matplotlib. Lab traces are generated in a temporary directory."""
import csv
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)
TEAL, AMBER, INK, GREY = "#087366", "#a85419", "#163642", "#536774"
TINT, WARM = "#ddf2eb", "#ffedda"
mpl.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.labelcolor": INK,
    "text.color": INK, "xtick.color": GREY, "ytick.color": GREY,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#a7bdbe",
    "svg.fonttype": "none", "svg.hashsalt": "robotics-course",
    "legend.frameon": False, "lines.linewidth": 2.4,
})
def chart(height=2.95):
    return plt.subplots(figsize=(5.4, height), layout="constrained")

def sheet():
    fig, ax = chart()
    ax.set(xlim=(0, 10), ylim=(0, 5))
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax

def label(ax, x, y, text, **kwargs):
    ax.text(x, y, text, ha=kwargs.pop("ha", "center"), va="center", **kwargs)

def arrow(ax, a, b, color=TEAL, style="-|>"):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle=style, lw=2, color=color, shrinkA=0, shrinkB=0))

def line(ax, a, b, **kwargs):
    ax.plot([a[0], b[0]], [a[1], b[1]], **kwargs)

def finish(fig, name):
    path = OUT / (name+".svg")
    fig.savefig(path, metadata={"Date": None}, facecolor="white")
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines())+"\n")
    plt.close(fig)

def table(file):
    with file.open() as stream:
        return list(csv.DictReader(stream))

def trace(work, script, fault=False):
    subprocess.run([sys.executable, "-B", ROOT/"labs"/(script+".py"), *(["--fault"] if fault else [])],
                   cwd=work, check=True, stdout=subprocess.DEVNULL)
    return table(work/(script+"-trace.csv"))

def series(rows, key):
    return [float(r[key]) for r in rows]

def grid(ax):
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#deeaeb", linewidth=.8)

def generate(work):
    # The first 100 front-sector measurements correspond to the module 01 fixture.
    fig, ax = chart()
    rows = trace(work, "01_loop")
    ax.plot(range(100), series(rows,"front_m"), color=TEAL, label="Measured range")
    ax.axhline(1.5, color=AMBER, ls="--", label="Stop threshold")
    ax.set(xlabel="Sample", ylabel="Front range (m)", xlim=(0,99))
    ax.legend(loc="lower center", bbox_to_anchor=(.5,1.0), ncol=2, fontsize=9); grid(ax); finish(fig,"robot-loop")

    fig, ax = chart()
    ax.plot(range(4), [0,.5,.5,.4], "o-", color=TEAL)
    for x,y,t in [(0.5,.20,"+0.50 m"),(1.5,.57,"0 m"),(2.6,.32,"−0.10 m")]:
        label(ax,x,y,t)
    ax.set(xticks=range(4), xticklabels=["300","550","550","500"], xlabel="Successive encoder readings (counts)",
           ylabel="Position (m)", ylim=(-.08,.65));grid(ax); finish(fig,"robot-programming")

    fig, ax=chart()
    ax.set_aspect("equal"); ax.set(xlim=(-.12,1.42),ylim=(-.2,1.27),xlabel="Base x (m)",ylabel="Base y (m)",
                                  xticks=[0,.2,.6,1.2],yticks=[0,.5,1.0])
    line(ax,(0,0),(.2,0),color=INK,lw=5)
    arrow(ax,(.2,0),(1.2,0),AMBER); arrow(ax,(.2,0),(.2,1),TEAL)
    ax.scatter([.2],[0],color=INK,zorder=3)
    label(ax,.68,.11,"0° beam",color=AMBER);label(ax,.55,1.02,"90° return",color=TEAL)
    ax.add_patch(Arc((.2,0),.34,.34,theta1=0,theta2=90,color=GREY));finish(fig,"robot-math")

    fig, ax=sheet()
    for x,c,t in [(0.05,TINT,"ROS 2\nnode"),(7.7,WARM,"Simulated\nbase")]:
        ax.add_patch(FancyBboxPatch((x,1.45),2.15,1.8,boxstyle="round,pad=0.07",facecolor=c,edgecolor=GREY))
        label(ax,x+1.075,2.38,t,weight="bold")
    arrow(ax,(2.3,2.9),(7.5,2.9));arrow(ax,(7.5,1.8),(2.3,1.8),AMBER)
    label(ax,4.9,3.8,"/cmd_vel",weight="bold");label(ax,4.9,3.27,"Twist · requested velocity",fontsize=10)
    label(ax,4.9,1.37,"/odom",weight="bold");label(ax,4.9,.85,"Odometry · wheel estimate",fontsize=10)
    finish(fig,"ros-interfaces")

    fig, ax=chart()
    rows=trace(work,"05_simulation",True)
    ax.plot(series(rows,"time_s"),series(rows,"odom_m"),color=TEAL,label="Wheel estimate")
    ax.plot(series(rows,"time_s"),series(rows,"truth_m"),"--",color=AMBER,label="Modeled body travel")
    ax.set(xlabel="Simulation time (s)",ylabel="Distance (m)");ax.legend();grid(ax);finish(fig,"robot-simulation")

    fig, ax=sheet()
    for start,deg in [(1.0,0),(6,60)]:
        base=(start,1.45); tip=(start+3*math.cos(math.radians(deg)),1.45+3*math.sin(math.radians(deg)))
        line(ax,base,tip,color=TEAL,lw=7)
        ax.add_patch(Circle(base,.13,facecolor=INK,zorder=3))
        arrow(ax,tip,(tip[0],tip[1]-1.1),AMBER)
        label(ax,tip[0]+.65,tip[1]-.5,"10 N",color=AMBER)
        mid=((base[0]+tip[0])/2,(base[1]+tip[1])/2)
        arrow(ax,mid,(mid[0],mid[1]-.6),AMBER);label(ax,mid[0]-.55,mid[1]-.28,"2 N",fontsize=10)
        arrow(ax,(start,.18),(tip[0],.18),GREY,"<->")
        label(ax,(start+tip[0])/2,.52,("0.20 m" if deg==0 else "0.10 m"),fontsize=9)
        label(ax,start,4.5,str(deg)+"°",weight="bold")
    finish(fig,"mechanics")

    fig,ax=sheet()
    ax.add_patch(Rectangle((1.0,.70),7.92,3.60,facecolor=TINT,edgecolor=TEAL,lw=2))
    for x in [2.26,7.66]:
        ax.add_patch(Circle((x,2.5),.306,color="white",ec=INK,lw=2))
        line(ax,(x,.39),(x,2.5),color=GREY,lw=.8,ls="--")
    arrow(ax,(2.26,.42),(7.66,.42),INK,"<->");label(ax,4.96,.10,"30 mm hole pitch")
    label(ax,4.96,2.65,"Ø 3.4 mm holes",weight="bold");label(ax,4.96,4.65,"44 mm plate width")
    finish(fig,"mechanical-design")

    fig,ax=sheet()
    x=lambda t:.6+.085*t
    line(ax,(x(0),2.4),(x(100),2.4),color=GREY,lw=1)
    for t in range(0,101,10):
        ax.scatter(x(t),2.4,s=65,facecolors="white" if t==50 else TEAL,edgecolors=AMBER if t==50 else TEAL,zorder=4)
        if t%20==0: label(ax,x(t),1.75,str(t),fontsize=10)
    arrow(ax,(x(40),3.3),(x(60),3.3),AMBER,"<->")
    label(ax,4.85,3.95,"20 ms between arrivals",weight="bold")
    label(ax,4.85,.72,"Timestamp (ms) · 50 ms sample missing")
    finish(fig,"embedded-electronics")

    fig,ax=sheet()
    arrow(ax,(.7,1),(8.9,1),GREY); label(ax,7.65,.55,"line of sight")
    origin=(3.1,1); end=(5.1,4.46)
    arrow(ax,origin,end,TEAL);line(ax,end,(5.1,1),color=GREY,ls="--",lw=1)
    arrow(ax,origin,(5.1,1),AMBER);ax.add_patch(Arc(origin,1.25,1.25,theta1=0,theta2=60,color=GREY))
    label(ax,6.65,4.17,"target speed 4 m/s",color=TEAL)
    label(ax,4.1,.4,"radial 2 m/s",color=AMBER);label(ax,4.07,1.45,"60°",fontsize=10)
    ax.scatter(.7,1,s=55,color=INK);label(ax,.83,1.55,"radar",fontsize=10)
    finish(fig,"sensors-actuators")

    fig,ax=chart()
    base=(0,0); joint=(.3*math.cos(math.pi/6),.15);tip=(joint[0]-.15,joint[1]+.3*math.sin(2*math.pi/3))
    line(ax,base,joint,color=AMBER,lw=5);line(ax,joint,tip,color=TEAL,lw=5)
    ax.scatter([0,joint[0],tip[0]],[0,joint[1],tip[1]],color=INK,zorder=3)
    label(ax,.14,.035,"link 1");label(ax,.32,.32,"link 2")
    label(ax,.27,.43,"tool (0.110, 0.410)")
    ax.set(xlim=(-.05,.51),ylim=(-.04,.47),xlabel="Base x (m)",ylabel="Base y (m)")
    ax.set_aspect("equal");grid(ax);finish(fig,"kinematics")

    fig,ax=chart()
    for fault,text,ls,c in [(False,"Loaded · 10 rad/s²","-",TEAL),(True,"Bare joint · 20 rad/s²","--",AMBER)]:
        rows=trace(work,"11_inertia",fault)
        ax.plot(series(rows,"time_s"),series(rows,"omega_rad_s"),ls,color=c,label=text)
    ax.legend();ax.set(xlabel="Time (s)",ylabel="Joint speed (rad/s)",xticks=[0,.05,.10,.15,.20]);grid(ax);finish(fig,"dynamics")

    fig,ax=chart()
    rows=trace(work,"12_control"); time=series(rows,"time_s")
    ax.axhline(1,color=GREY,ls=":",label="Target")
    ax.plot(time,series(rows,"command_equivalent_m_s"),"--",color=AMBER,label="Applied command")
    ax.plot(time,series(rows,"speed_m_s"),color=TEAL,label="Wheel speed")
    ax.set(xlabel="Time (s)",ylabel="Speed or input (m/s)",ylim=(0,1.65))
    ax.legend(loc="upper right",fontsize=9);grid(ax);finish(fig,"feedback-control")

    fig,ax=chart()
    rows=trace(work,"13_camera",True)
    ax.plot([0,5],[0,5],":",color=GREY,label="Exact estimate")
    ax.plot(series(rows,"truth_m"),series(rows,"depth_m"),"o-",color=TEAL,label="Width short by 2 px")
    ax.set(xlim=(0,4.4),ylim=(0,5.4),xlabel="Reference depth (m)",ylabel="Estimated depth (m)",xticks=[0,1,2,3,4])
    ax.legend();grid(ax);finish(fig,"computer-vision")

    fig,ax=chart()
    rows=trace(work,"14_plan")
    ax.scatter([3]*4,[1,2,3,4],marker="s",s=130,color=GREY,label="Wall")
    ax.plot(series(rows,"x_cell"),series(rows,"y_cell"),"o-",color=TEAL,ms=4)
    label(ax,-.05,2.55,"Start");label(ax,6,2.55,"Goal")
    ax.set(xticks=range(7),yticks=range(5),xlabel="Column",ylabel="Row",ylim=(-.4,4.7),xlim=(-.65,6.7))
    ax.set_aspect("equal");grid(ax);ax.legend(loc="upper left",fontsize=9);finish(fig,"navigation-slam")

    fig,ax=chart(2.55)
    rows=trace(work,"15_policy")
    for y,key,c in [(1,"majority_action",AMBER),(0,"learned_action",TEAL)]:
        correct=sum(r[key]==r["recorded_action"] for r in rows)
        ax.barh(y,len(rows),color="#e8eeee",height=.45);ax.barh(y,correct,color=c,height=.45)
        label(ax,correct-1.6,y,str(correct),ha="right",color="white",weight="bold")
    ax.set(xlim=(0,80),ylim=(-.65,1.65),yticks=[0,1],yticklabels=["Learned","Majority"],xlabel="Correct labels out of 80 held-out samples")
    finish(fig,"robot-learning")

    fig,ax=chart()
    rows=trace(work,"16_watchdog"); t=series(rows,"tick_ms");age=series(rows,"age_ms")
    ax.axvspan(60,90,color=WARM,label="Drive disabled");ax.axhline(30,color=GREY,ls=":",label="Age limit")
    ax.plot(t,age,"o-",color=TEAL,ms=4,label="Age at each tick");ax.legend(loc="upper left",fontsize=9)
    ax.set(xlabel="Control time (ms)",ylabel="Observation age (ms)",xticks=range(0,101,20));grid(ax);finish(fig,"system-integration")

    fig,ax=chart()
    for offset,fault,text,c,marker in [(-.1,False,"Nominal observations",TEAL,"o"),(.1,True,"Biased observations",AMBER,"x")]:
        rows=trace(work,"17_capstone",fault)
        ax.scatter([float(r["seed"])+offset for r in rows],
                   [100*(float(r["odometry_error_m"])-float(r["fused_error_m"])) for r in rows],
                   label=text,color=c,marker=marker)
    ax.axhline(0,color=GREY,lw=1);ax.legend(loc="center right",fontsize=9)
    ax.set(xlabel="Paired trial seed",ylabel="Error reduction (cm)",xticks=range(10))
    grid(ax);finish(fig,"engineering-capstone")

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        generate(Path(temp))
