import {film,sky,ground,tree,rock,bush,flower,cloud,mountains,water,iceFloe,jet,house,fence,at,path,firs} from "what-if-kit/world";
import {cat,robot} from "what-if-kit/characters";
export default film({title:"World samples",shots:{garden:2,house:2,ice:2,water:2},build:w=>{
 w.addFar(sky(),mountains(),at(cloud(),[2,7,-18]));
 w.add(ground(28),at(house(),[0,0,-5]),fence([-6,-1],[-1,-1]),fence([1,-1],[6,-1]),path([[0,-3],[0,1],[1,5],[4,10]],1.5),at(tree(),[-4,0,-3]),at(bush(),[2,0,1]),at(rock(),[2.7,0,1]),firs([[5,0,-5,5],[7,0,-6,7]]));
 for(let n=0;n<12;n++)w.add(at(flower(n%2?"#ff8b89":"#ffe266"),[-2.5+n*.14,0,1+Math.sin(n)*.27]));
 water(w,[40,38],[34,-.28,0]);
 for(let i=0;i<5;i++)w.add(at(iceFloe(1.45,i+1),[29+3*i,0,i%2?0:-.6]));
 const spray=jet(w,[33,-.2,-3],[37,-.2,-3],{arc:3.4});
 const kitty=w.actor(cat()), tin=w.actor(robot());
 return {
 garden:{camera:(_,k)=>({from:[-2+k,1.1,4.6],to:[-1.4,.65,1]}),play:t=>kitty.show({at:[-1.45,0,1.6],heading:24,pose:{ph:t*4,run:0},face:"smile"})},
 house:{camera:(_,k)=>({from:[3-k*3,3,10-k],to:[0,1.8,-3]}),play:t=>tin.show({at:[0,0,0],pose:{ph:t*4,run:0,arms:1},face:"cheer"})},
 ice:{camera:(_,k)=>({from:[31+3*k,2,6],to:[33.5,.8,0]}),play:t=>{kitty.show({at:[32,0,0],pose:{ph:t*3,run:0},face:"cool"});tin.show({at:[35,0,-.6],pose:{ph:t*4,run:0,arms:1},face:"happy"})}},
 water:{camera:(_,k)=>({from:[37-4*k,2.8,4],to:[35,1.25,-3]}),play:t=>spray.show(t)}
 };
}});
