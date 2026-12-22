#!/usr/bin/env python


def recreate_linedisplay():
	parttemplate='{{X_{PART}}}{{MKUP_{PART}}}{{{PART}}}{{NOMKUP}}'
	linetemplate='{}{}{}'.format(parttemplate.format(PART='LGUTTER'),parttemplate.format(PART='DATA'),parttemplate.format(PART='RGUTTER'),)
	linetemplate='{X_LGUTTER}{MKUP_LGUTTER}{LGUTTER}{NOMKUP}{X_DATA}{MKUP_DATA}{DATA}{NOMKUP}{X_RGUTTER}{MKUP_RGUTTER}{RGUTTER}{NOMKUP}'
	guttertemplate='{{{LR}_PAD}}{{MKUP_LNR}}{{LNR}}{{NOMKUP}}{{{LR}_PAD}}'
	lguttertpl=guttertemplate.format(LR='L')
	rguttertpl=guttertemplate.format(LR='R')
	tplvars=linetemplate.replace('{',' ').replace('}',' ').split()
	tplkv={k:f'{{{k}}}' for k in tplvars}
	tplkv['LGUTTER']=lguttertpl
	tplkv['RGUTTER']=rguttertpl
	linetemplate=linetemplate.format(**tplkv)
	print(linetemplate)

def load_linedisplay():
	dataline={
		'temp' : '{{NOMKUP}{L_PAD}{NOMKUP}{X_DATA}{MKUP_DATA}{DATA}{NOMKUP}{X_RGUTTER}{MKUP_RGUTTER}{R_PAD}{MKUP_LNR}{LNR}{NOMKUP}{R_PAD}{NOMKUP}',
	    'keys' : ['x_lgutter', 'mkup_lgutter', 'l_pad', 'mkup_lnr', 'lnr', 'nomkup', 'l_pad', 'nomkup', 'x_data', 'mkup_data', 'data', 'nomkup', 'x_rgutter', 'mkup_rgutter', 'r_pad', 'mkup_lnr', 'lnr', 'nomkup', 'r_pad', 'nomkup'],
	    'vars' : ['X_LGUTTER','MKUP_LGUTTER','L_PAD','MKUP_LNR','LNR','NOMKUP','L_PAD','NOMKUP','X_DATA','MKUP_DATA','DATA','NOMKUP','X_RGUTTER','MKUP_RGUTTER','R_PAD','MKUP_LNR','LNR','NOMKUP','R_PAD','NOMKUP']}
	dataline['dict']= {k:v for k,v in zip(dataline['keys'],dataline['vars'])}

	'X_LGUTTER}{MKUP_LGUTTER}{L_PAD}{MKUP_LNR}{LNR}{NOMKUP}{MKUP_LGUTTER}{R_PAD}{NOMKUP}'
	return dataline