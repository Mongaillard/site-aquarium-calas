# carte.py : avec CARTE=1 (Google Colab, colab/calcule.py), Cycles calcule sur la carte graphique. Sans elle, rien ne change.
import os
def sur_carte(sc):
    if os.environ.get('CARTE')!='1': return sc
    import bpy,addon_utils
    if 'cycles' not in bpy.context.preferences.addons: addon_utils.enable('cycles',default_set=True)
    p=bpy.context.preferences.addons['cycles'].preferences
    for genre in('OPTIX','CUDA'):
        try: p.compute_device_type=genre; p.refresh_devices()
        except Exception: continue
        D=[d for d in p.devices if d.type==genre]
        if D:
            for d in p.devices: d.use=d.type==genre
            sc.cycles.device='GPU'; print('carte',genre,D[0].name,flush=True); return sc
    print('carte absente : calcul sur le processeur',flush=True); return sc
