import sys,time; from bl import *; import creat as K
def M(camel=(.42,.26,.13),horse=(.13,.05,.022)):
    return dict(body=mat('b',horse,.42,bump=.06,scale=90,var=.12,sheen=.2),camel=mat('cm',camel,.9,bump=.55,scale=55,var=.18,sheen=.5,stretch=(1,1,.35)),oryx=mat('ox',(.72,.64,.52),.8,bump=.1,scale=80,var=.08,sheen=.3),
    hair=mat('h',(.015,.01,.008),.5,bump=.6,scale=60,stretch=(.25,1,1)),dark=mat('d',(.02,.015,.01),.5),
    robe=mat('r',(.66,.58,.45),.9,bump=.15,scale=70,var=.07,sheen=.3),cloak=mat('c',(.085,.045,.025),.9,bump=.25,scale=80,var=.12,sheen=.4,trans=.22),skin=mat('s',(.30,.15,.08),.5,var=.08),beard=mat('be',(.012,.009,.008),.7,bump=.8,scale=90),
    turban=mat('t',(.76,.70,.59),.9,bump=.35,scale=70,var=.08,sheen=.3),sleeve=mat('sl',(.66,.58,.45),.9,var=.06),hand=mat('ha',(.30,.15,.08),.5,var=.05),shaft=mat('sh',(.25,.14,.06),.5),steel=mat('st',(.8,.8,.82),.2,1,var=.03),
    veil=mat('v',(.40,.035,.04),.85,bump=.15,scale=70,var=.1,sheen=.4,trans=.35),cloth=mat('cl',(.42,.045,.03),.9,bump=.2,scale=70,var=.1,trans=.3),cloth2=mat('cl2',(.60,.38,.13),.9,bump=.3,scale=50,var=.18),trim=mat('tr',(.7,.45,.12),.4,.6,var=.05),gift=mat('g',(.6,.35,.1),.35,.8))
