import sys; from PIL import Image
o,n,*f=sys.argv[1:]; n=int(n); I=[Image.open(x).convert('RGB') for x in f]; w,h=I[0].size; W=Image.new('RGB',(w*n,h*((len(I)+n-1)//n)))
for i,x in enumerate(I): W.paste(x.resize((w,h)),(i%n*w,i//n*h))
W.save(o)
