# Renders the shop floor PDF to PNG so that it can be looked at.
import pypdfium2 as p, os
src='/srv/desk/b/Factory_files/Factory management/Shopfloor_KW47.pdf'
d=p.PdfDocument(src)
for i in range(len(d)):
    d[i].render(scale=2).to_pil().save('/srv/desk/b/scratch/shopfloor_%d.png'%(i+1))
print('pages',len(d), d.get_metadata_dict())
