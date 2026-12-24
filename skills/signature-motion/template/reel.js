// The timeline. draw(b) paints one instant; b = beats from the start. This is the showreel's structure as a WORKED EXAMPLE:
// keep the grammar (one hero, each exit is the next entrance), replace the story, words, order and acts with your own.
const tiles=[[quilt,1,2],[squash,.1,.85],[liquid,.6,2.3],[quilt,4.2,3],[stretch,0,1],[x=>runner(x),1,1.9],[loop,.05,.93],[bounceWord,1.2,2],[quilt,2,1.1],[liquid,1.7,1.3],[quilt,5,2]];
function prepare(b){if(b>23.2&&b<26.8)prepMosaic(b-23.35,tiles)}
function draw(b){
 if(b<4)bounceWord(b,{word:'motion'});
 else if(b<12){quilt(b-4);if(b>11.72){bg.off=true;squash(b-12);bg.off=false}}
 else if(b<13)squash(b-12);
 else if(b<14)stretch(b-13);
 else if(b<15)loop(b-14);
 else if(b<16)hold(b-15);
 else if(b<20)liquid(b-16,{from:holdGeo('hold')});
 else if(b<23.35)runner(b-20);
 else if(b<26.72)mosaic(b-23.35,{n:tiles.length,main:u=>runner(u<.65?u+3.35:.6+((u-.25)%1))});
 else signOff(b-26.72,{word:'Claude',line:'Motion designer. Made with code.',fromR:mosaicDotR()});
}
