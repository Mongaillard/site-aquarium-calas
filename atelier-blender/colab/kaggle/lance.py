# lance.py : envoie un calcul à Kaggle, le suit, et en rapporte les fichiers.  Ni clé ni mot de passe ici.
#   lance.py <pseudo> formes <cle.txt> "<formes>" "<noms>" [titre]   |   lance.py <pseudo> lent … (pareil, sans carte graphique ni file d'attente : deux heures par forme)   |   lance.py <pseudo> atelier <cle.txt> "<travaux>" "<noms>" [titre] [titres des calculs dont il reprend les formes]   |   lance.py <pseudo> etat [titre]   |   lance.py <pseudo> rapporte <dossier> [motif] [titre]   |   lance.py <pseudo> reste
import sys,os,re,json; from kagglesdk import KaggleClient; from kagglesdk.kernels.types import kernels_api_service as K
ICI=os.path.dirname(os.path.abspath(__file__)); qui,ordre,*a=sys.argv[1:]; JETON=os.environ.get('JETON','')      # un fichier privé, hors du dépôt ; sinon une fausse clé, remplacée en route par le secret réseau
C=KaggleClient(api_token=open(JETON).read().strip() if JETON else 'KGAT_'+'0'*32); C_=C; C=C.kernels.kernels_api_client
def titre(i): return a[i] if len(a)>i else 'formes-creatures'
if ordre in('formes','lent','atelier'):
    q=K.ApiSaveKernelRequest(); t=titre(3) if len(a)>3 or ordre!='atelier' else 'atelier-creatures'; s=open(ICI+'/calcul.py').read().replace('@MODE@','atelier' if ordre=='atelier' else 'formes').replace('@REGLAGES@',os.environ.get('REGLAGES','')).replace('@CLE@',open(a[0]).read().strip()).replace('@LISTE@',a[1]).replace('@NOMS@',a[2])
    q.slug=f'{qui}/{t}'; q.new_title=t; q.text=s; q.language='python'; q.kernel_type='script'; q.is_private=True; q.enable_gpu=ordre!='lent'; q.enable_internet=True; q.machine_shape='NvidiaTeslaT4' if q.enable_gpu else ''; q.session_timeout_seconds=7200 if ordre=='formes' else 36000
    if ordre=='atelier': q.kernel_data_sources=[f'{qui}/{x}' for x in(a[4].split() if len(a)>4 else ['formes-creatures'])]
    r=C.save_kernel(q); print(r.ref,r.version_number,r.error or 'parti')
elif ordre=='etat':
    q=K.ApiGetKernelSessionStatusRequest(); q.user_name,q.kernel_slug=qui,titre(0); r=C.get_kernel_session_status(q); print(r.status,r.failure_message or '')
elif ordre=='journal':      # ce que la machine a écrit jusqu'ici (elle peut être encore au travail) : on écoute 12 secondes
    import requests,time; q=K.ApiGetKernelSessionLogsStreamRequest(); q.user_name,q.kernel_slug=qui,titre(0); r=C.get_kernel_session_logs_stream(q); fin=time.time()+12
    try:
        for l in r.iter_lines(decode_unicode=True):
            if l: print(l[:600])
            if time.time()>fin: break
    except requests.exceptions.RequestException as x: print('(flux coupé)',type(x).__name__)
elif ordre=='rapporte':
    import requests; D=a[0]; m=re.compile(a[1] if len(a)>1 else '.'); page=None; journal=''
    while True:
        q=K.ApiListKernelSessionOutputRequest(); q.user_name,q.kernel_slug=qui,titre(2); q.page_size=100
        if page: q.page_token=page
        r=C.list_kernel_session_output(q); journal=r.log or journal
        for f in r.files or []:
            d=os.path.realpath(os.path.join(D,f.file_name)); assert d.startswith(os.path.realpath(D)+os.sep),f.file_name
            if m.search(f.file_name) and not os.path.exists(d):
                os.makedirs(os.path.dirname(d),exist_ok=True); x=requests.get(f.url,timeout=300); x.raise_for_status(); open(d+'.part','wb').write(x.content); os.rename(d+'.part',d); print(f.file_name,len(x.content)//1024,'Ko')
        page=r.next_page_token
        if not page: break
    if journal: os.makedirs(D,exist_ok=True); open(D+'/journal-complet.txt','w').write(journal)
elif ordre=='reste': r=C.get_accelerator_quota_statistics(K.ApiGetAcceleratorQuotaStatisticsRequest()); print(r.to_dict() if hasattr(r,'to_dict') else r)
