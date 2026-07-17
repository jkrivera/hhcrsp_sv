import numpy as np
from math import *
from geopy import distance 
import warnings
import pandas as pd

warnings.filterwarnings("ignore")


#%% READING EXPERIMENTS
def reading_exp(exp):
    with open(exp + '.txt') as f:
        lines = f.readlines()
    ninst = len(lines)
    for i in range(ninst):
        lines[i] = lines[i].replace("\n","")
        lines[i] = lines[i].split(",")
        
    return lines


#%% Data generation
def New_data(ins):
    kk = int(ins[0])
    n = int(ins[1])
    d = int(ins[2])
    P = 4
    ln = int(ins[3])
    sem = int(ins[4])
    
    global nro_ins
    global lk
    
    # Sets
    # Delivery nodes
    Vd=[i for i in range(1,n+1)] #reservo el nodo 0 para el Depot
    # Pickup nodes
    Vp=[i for i in range(n+1,(2*n)+1)]
    # Lunch nodes
    Vl=[i for i in range(ln)]
    # All nodes
    V=[0]+Vd+Vp
    Vt=Vd+Vp
    
    # Service time
    s = 60
    
    # Working day duration (big M)
    E  = 4*60
    L  = 6*60
    M  = (8*60)+120 # working time + lunch time
    MG = M+60
    
    # Lunch time windows
    a = E
    b = L
    
    # Maximum waiting time
    T = 20
    Fvel= (60/40)
    
    # Demand
    q={}
    q[0]=0
    for i in Vd:
        q[i]=1
    
    for i in Vp: 
        q[i]=-1

    # Coordinates
    VT=[0]+Vd
    
    #Read the coordinates
    coord = pd.read_excel('Instances/Random_Dif32/%d.xlsx'%(kk),sheet_name='Location_data')
    #coord = pd.read_excel('Instances/Real/%d.xlsx'%(kk),sheet_name='Location_data')
    
    #read deports locations and searh the closest one
    depot_data=pd.read_excel('Geocoding_list.xlsx',sheet_name='depots')
    
    lat_aux=coord.iloc[0][1]
    lon_aux=coord.iloc[0][2]
    tupla1=(lat_aux,lon_aux)
    
    dis_depot=[]
    for i in range(len(depot_data)):
        tupla_aux=(depot_data.iloc[i]['Latitud'],depot_data.iloc[i]['Longitud'])
        dis_depot.append(distance.distance(tupla_aux, tupla1).km)
       
    minima=min(dis_depot)
    depot1=dis_depot.index(minima)
    
    coor_lat=[depot_data.iloc[depot1]['Latitud']]
    coor_lon=[depot_data.iloc[depot1]['Longitud']]
    

    for i in Vd:
        coor_lat.append(coord.iloc[i-1][1])
        coor_lon.append(coord.iloc[i-1][2])
        
    
    for i in Vp:
        coor_lat.append(coor_lat[i-(n)])
        coor_lon.append(coor_lon[i-(n)])
    
    coor_lat_ln=[]
    coor_lon_ln=[]
    for i in range(n,n+ln):
        coor_lat_ln.append(coord.iloc[i][1])
        coor_lon_ln.append(coord.iloc[i][2])
    
    
    TT={}
    # Compute distances
    for i in V:
        lat_aux=coor_lat[i]
        lon_aux=coor_lon[i]
        tupla_aux=(lat_aux,lon_aux)
        for j in V:
            lat_aux1=coor_lat[j]
            lon_aux1=coor_lon[j]
            tupla_aux1=(lat_aux1,lon_aux1)
            TT[i,j]=round((Fvel)*distance.distance(tupla_aux, tupla_aux1).km,3)
    
    
    #Build the distances matrix between pickups nodes- lunch nodes - delivery nodes
    Lt={}
    lk=[]
    distVlVd=0;distVpVl=0
    TTVpVl={};TTVlVd={}
    for i in Vp:
        lunch=[]
        Lista_ln=[]
        lat_aux1=coor_lat[i]
        lon_aux1=coor_lon[i]
        tupla_aux1=(lat_aux1,lon_aux1)
        for j in Vd:
            distaLn=[]
            lat_aux2=coor_lat[j]
            lon_aux2=coor_lon[j]
            tupla_aux2=(lat_aux2,lon_aux2)
            for k in Vl:
                lat_aux=coor_lat_ln[k]
                lon_aux=coor_lon_ln[k]
                tupla_aux=(lat_aux,lon_aux)
                distVlVd=round((Fvel)*(distance.distance(tupla_aux, tupla_aux1).km),3)
                distVpVl=round((Fvel)*(distance.distance(tupla_aux, tupla_aux2).km),3)
                distaLn.append(distVpVl+distVlVd)
                TTVpVl[i,k]=distVpVl
                TTVlVd[k,j]=distVlVd
                
            lunch=distaLn.index(min(distaLn))
            Lt[i,j]=min(distaLn)
            Lista_ln.append(lunch)
        lk.append(Lista_ln)

    arcs_v = [(i,j) for i in V for j in V if i!=j]
    
    arcs_w = [(i,j) for i in Vp for j in Vd]
    
    arcs_l = [(i,j) for i in Vp for j in Vd]
    
    for i in range(1, 2*n+1):
        arcs_v.append((i, 2*n+1))
        arcs_v.append((2*n+1, i))
    V.append(2*n+1)
    for i in V:
        TT[i, 2*n+1] = TT[i, 0]
        TT[2*n+1, i] = TT[0, i]



    rnd=np.random
    rnd.seed(4)
    TWa = []
    TWb = []
    for i in Vd:
        if rnd.rand() <= 0.7:
            TWa.append(0)
            TWb.append(10*60)
        else:
            if rnd.rand() <= 0.5:
                TWa.append(0)
                TWb.append(5*60)
            else:
                TWa.append(5*60)
                TWb.append(10*60)
        
    
    return arcs_v,arcs_l,Vt,Vl,V,Vd,Vp,VT,TT,Lt,s,q,T,L,E,M,MG,TWa,TWb,a,b,coor_lat,coor_lon,coor_lat_ln,coor_lon_ln,lk,kk,n,d,P,ln,TTVpVl,TTVlVd


exp = 'exp1' #'expAll'
instances = reading_exp(exp)

for ins in instances:
    
    arcs_v,arcs_l,Vt,Vl,V,Vd,Vp,VT,TT,Lt,s,q,T,L,E,M,MG,TWa,TWb,a,b,coor_lat,coor_lon,coor_lat_ln,coor_lon_ln,lk,kk,n,d,P,ln,TTVpVl,TTVlVd = New_data(ins)
    
    print('---------------------------------------------------------------------------------------------')
    print(f'--- Instancia %d ---'%(int(ins[0])))
    print('Instance: id =',kk,', n =',n,', P =',P,', ln =',ln,', d =',d)
    print('Read')