// maths used by story files, also outside the browser
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,u)=>a+(b-a)*u;
export const keys=K=>t=>{let i=0;while(i<K.length-2&&t>K[i+1][0])i++;return mix(K[i][1],K[i+1][1],sm(K[i][0],K[i+1][0],t))};
export const curve=P=>{const d=[],k=[],n=P.length;for(let i=0;i<n-1;i++)d[i]=(P[i+1][1]-P[i][1])/(P[i+1][0]-P[i][0]);for(let i=0;i<n;i++)k[i]=i==0?d[0]:i==n-1?d[i-1]:d[i-1]*d[i]<=0?0:2*d[i-1]*d[i]/(d[i-1]+d[i]);return t=>{let i=0;while(i<n-2&&t>P[i+1][0])i++;const h=P[i+1][0]-P[i][0],u=cl((t-P[i][0])/h),a=P[i],b=P[i+1];return(2*u**3-3*u*u+1)*a[1]+(u**3-2*u*u+u)*h*k[i]+(-2*u**3+3*u*u)*b[1]+(u**3-u*u)*h*k[i+1]}};
