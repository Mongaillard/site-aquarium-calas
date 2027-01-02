import os,glob
def travail(n,c,urgent=False):
    """met un travail en file ; urgent : devant les autres"""
    k=len(glob.glob('/content/faits/*'))*100+len(glob.glob('/content/travaux/*'))+1+(0 if urgent else 50); f=f'/content/travaux/{k:06d}-{n}'; open(f+'.tmp','w').write(c+chr(10)); os.rename(f+'.tmp',f+'.sh')
