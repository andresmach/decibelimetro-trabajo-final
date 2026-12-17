// Ruteador de dos capas (F.Cu y B.Cu) con grilla de 0,1 mm y negociación de congestión (tipo PathFinder).
// Entrada y salida de texto: ver rutear.py.  g++ -O2 -o rutear rutear.cpp
#include <bits/stdc++.h>
using namespace std;
int W,H,NR; struct P{float x,y;};
static bool dentro(const vector<P>&p,float x,float y){bool c=false;for(size_t i=0,j=p.size()-1;i<p.size();j=i++)
  if((p[i].y>y)!=(p[j].y>y)&&x<(p[j].x-p[i].x)*(y-p[i].y)/(p[j].y-p[i].y)+p[i].x)c=!c;return c;}
template<class F>void celdas(const vector<P>&p,F f){float a=1e9,b=-1e9,c=1e9,d=-1e9;for(auto&q:p){a=min(a,q.x);b=max(b,q.x);c=min(c,q.y);d=max(d,q.y);}
  for(int y=max(0,(int)floor(c*10));y<=min(H-1,(int)ceil(d*10));y++)for(int x=max(0,(int)floor(a*10));x<=min(W-1,(int)ceil(b*10));x++)
    if(dentro(p,x/10.f,y/10.f))f(y*W+x);}
struct Net{int clase;vector<vector<int>> comp;vector<vector<int>> tramos;};
int main(int c,char**v){ifstream in(v[1]);ofstream out(v[2]);in>>W>>H>>NR;int A=W*H;
  // mapas: 0..1 pista fina F/B, 2..3 pista media F/B, 4 vía
  vector<vector<int>> fijo(5,vector<int>(A,0)),uso(5,vector<int>(A,0));vector<vector<float>> hist(5,vector<float>(A,0));
  vector<Net> N(NR+1);string t;
  while(in>>t){if(t=="O"){int m,n,k;in>>m>>n>>k;vector<P>p(k);for(auto&q:p)in>>q.x>>q.y;
      celdas(p,[&](int i){int&f=fijo[m][i];if(f==0)f=n;else if(f!=n)f=-1;});}
    else if(t=="N"){int n,cl;in>>n>>cl;N[n].clase=cl;}
    else if(t=="T"){int n,g,l,k;in>>n>>g>>l>>k;vector<P>p(k);for(auto&q:p)in>>q.x>>q.y;auto&C=N[n].comp;if((int)C.size()<=g)C.resize(g+1);
      celdas(p,[&](int i){C[g].push_back(l*A+i);});}}
  const int dx[8]={1,-1,0,0,1,1,-1,-1},dy[8]={0,0,1,-1,1,-1,1,-1};
  // radios (en celdas) entre ejes: [objeto: fina, media, vía][mapa: fina, media, vía]
  const double R[3][3]={{3.5,4.5,5.5},{4.5,5.5,6.5},{5.5,6.5,8.5}};  // vía-vía 0,85 mm: 0,55 mm entre agujeros de 0,3
  vector<int> orden;for(int n=1;n<=NR;n++)if(N[n].comp.size()>1)orden.push_back(n);
  auto marca=[&](int n,int s){ // suma o resta la ocupación de la red n, sin contar dos veces una celda
    vector<unordered_set<int>> z(5);int cl=N[n].clase;
    auto disco=[&](int i,int ob,int m,double r){int x=i%W,y=i/W,q=ceil(r);for(int b=-q;b<=q;b++)for(int a=-q;a<=q;a++)if(a*a+b*b<r*r-1e-6&&x+a>=0&&x+a<W&&y+b>=0&&y+b<H)z[m].insert((y+b)*W+x+a);};
    for(auto&T:N[n].tramos)for(size_t k=0;k<T.size();k++){int l=T[k]/A,i=T[k]%A;disco(i,cl,l,R[cl][0]);disco(i,cl,2+l,R[cl][1]);disco(i,cl,4,R[cl][2]);
      if(k&&T[k-1]/A!=l){for(int q=0;q<2;q++){disco(i,2,q,R[2][0]);disco(i,2,2+q,R[2][1]);}disco(i,2,4,R[2][2]);}}
    for(int m=0;m<5;m++)for(int i:z[m])uso[m][i]+=s;};
  vector<float> g(2*A);vector<int> de(2*A);vector<int> vis(2*A,0);int sello=0;float pres=0.5;int falla=0;
  for(int it=1;it<=120;it++){falla=0;int conf=0;
    for(int n:orden){Net&R0=N[n];if(it>1){bool malo=false;marca(n,-1);
        for(auto&T:R0.tramos)for(size_t k=0;k<T.size();k++){int l=T[k]/A,i=T[k]%A;if(uso[2*R0.clase+l][i])malo=true;if(k&&T[k-1]/A!=l&&uso[4][i])malo=true;}
        if(!malo&&R0.tramos.size()+1==R0.comp.size()){marca(n,1);continue;}conf++;}
      R0.tramos.clear();int K=R0.comp.size();vector<char> listo(K,0);listo[0]=1;vector<int> origen=R0.comp[0];
      unordered_map<int,int> meta;for(int k=1;k<K;k++)for(int q:R0.comp[k])meta[q]=k;
      for(int paso=1;paso<K;paso++){sello++;priority_queue<pair<float,int>,vector<pair<float,int>>,greater<>> Q;
        for(int s:origen){g[s]=0;de[s]=-1;vis[s]=2*sello-1;Q.push({0,s});}int fin=-1;
        auto libre=[&](int m,int i){int f=fijo[m][i];return f==0||f==n;};
        while(!Q.empty()){auto[d,s]=Q.top();Q.pop();if(vis[s]==2*sello)continue;vis[s]=2*sello;auto itM=meta.find(s);
          if(itM!=meta.end()&&!listo[itM->second]){fin=s;break;}
          int l=s/A,i=s%A,x=i%W,y=i/W;
          auto prueba=[&](int q,float w){if(vis[q]==2*sello)return;float e=d+w;if(vis[q]!=2*sello-1||e<g[q]){vis[q]=2*sello-1;g[q]=e;de[q]=s;Q.push({e,q});}};
          for(int k=0;k<8;k++){int X=x+dx[k],Y=y+dy[k];if(X<0||Y<0||X>=W||Y>=H)continue;int j=Y*W+X,m=2*R0.clase+l;if(!libre(m,j))continue;
            float w=(k<4?1:1.414f)*(1+hist[m][j])*(1+pres*uso[m][j]);
            if(de[s]>=0&&de[s]/A==l){int D=i-de[s]%A;if(D!=j-i)w+=.6f;}prueba(l*A+j,w);}
          if(libre(4,i)&&libre(2*R0.clase+1-l,i))prueba((1-l)*A+i,14*(1+hist[4][i])*(1+pres*uso[4][i]));}
        if(fin<0){falla++;if(it==120)cerr<<"sin camino red "<<n<<"\n";break;}
        vector<int> T;for(int s=fin;s>=0;s=de[s])T.push_back(s);reverse(T.begin(),T.end());listo[meta[fin]]=1;
        for(int q:R0.comp[meta[fin]])origen.push_back(q);for(int q:T)origen.push_back(q);R0.tramos.push_back(T);}
      marca(n,1);}
    // historia en los conflictos
    int choques=0;for(int n:orden){marca(n,-1);for(auto&T:N[n].tramos)for(size_t k=0;k<T.size();k++){int l=T[k]/A,i=T[k]%A,m=2*N[n].clase+l;if(uso[m][i]){hist[m][i]+=.4f;choques++;}
        if(k&&T[k-1]/A!=l&&uso[4][i]){hist[4][i]+=.4f;choques++;}}marca(n,1);}
    if(it%5==0||!choques)cerr<<"iteración "<<it<<": "<<choques<<" celdas en conflicto, "<<falla<<" redes sin camino\n";if(!choques)break;pres=min(pres*1.35f,60.f);}
  for(int n:orden)for(auto&T:N[n].tramos){out<<n<<" "<<T.size();for(int s:T)out<<" "<<s/A<<" "<<(s%A)%W<<" "<<(s%A)/W;out<<"\n";}
}
