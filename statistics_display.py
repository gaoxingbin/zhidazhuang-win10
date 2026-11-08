"""Read-only labels for funding-cycle observations."""
from display_rounding import whole

def capacity_text(value,details=None,partial=False):
    if value is None:return '未记录（当时档位或总资产未知）'
    label=str(value)+'注'
    if details:
        mode,rate,index=details['choice'].split(':')
        tier=('注码'+rate+'%') if mode=='count' else ('资金×'+format((13+int(index))/10,'.1f'))
        label+='（'+tier+'，峰值注额'+whole(details['stake'])+'）'
    if partial:label+='〔仅已知档位期间〕'
    return label
