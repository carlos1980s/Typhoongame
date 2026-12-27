import sherpa_onnx,numpy as np,soundfile as sf,os,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
d='kokoro-en-v0_19'
t=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=d+'/model.onnx',voices=d+'/voices.bin',tokens=d+'/tokens.txt',data_dir=d+'/espeak-ng-data'),num_threads=2)))
XO,SON,ENG,WEP,RAD=(9,1.05),(6,1.0),(10,1.05),(5,1.05),(6,.95,1.08)
L=dict(
 dive=(XO,"Dive, dive! Flood main ballast."),rise=(XO,"Blow all tanks! Surface!"),pd=(XO,"Periscope depth, Captain."),up=(XO,"Up scope."),battle=(XO,"Battle stations! Battle stations!"),stand=(XO,"Stand down from battle stations."),
 brace=(XO,"Depth charges! Brace!"),hard=(XO,"Torpedo in the water! Hard over!"),deep=(XO,"We are too deep, Captain!"),talk=(XO,"Three hundred metres. The hull is talking."),deck=(XO,"Captain on deck."),helm=(XO,"The helm is yours, Captain."),
 stop=(XO,"All stop."),slow=(XO,"Ahead slow, aye."),half=(XO,"Ahead half, aye."),full=(XO,"All ahead full!"),astern=(XO,"All back, aye."),course=(XO,"New course laid in."),well=(XO,"Well done, Captain. Take us home."),quiet=(XO,"All hands, silent running."),bottom=(XO,"We have struck the bottom!"),orders=(XO,"New orders from fleet, Captain."),
 contact=(SON,"New contact on sonar, Captain."),frig=(SON,"Contact classified. Frigate."),subm=(SON,"Contact classified. Submarine. Very quiet."),merch=(SON,"Merchant vessel. Civilian. Hold fire."),dest=(SON,"Contact classified. Destroyer. She is hunting."),heli=(SON,"Helicopter overhead. Dipping sonar!"),
 pinged=(SON,"They are pinging us."),lost=(SON,"We have lost the contact."),evade=(SON,"They have lost us."),layer=(SON,"We are below the cold layer."),breaking=(SON,"I hear her breaking up."),clear=(SON,"The sea is quiet."),incoming=(SON,"Enemy torpedo, closing fast!"),fooled=(SON,"It took the decoy!"),solution=(SON,"Firing solution is good."),whale=(SON,"Biologic, Captain. Just a whale."),
 react=(ENG,"Reactor is critical. Power is yours."),hot=(ENG,"Reactor is running hot, Captain!"),scram=(ENG,"Reactor scram! We are on batteries."),flood=(ENG,"Flooding! We are taking on water!"),fire=(ENG,"Fire! Fire on board!"),fixed=(ENG,"Damage is contained."),air=(ENG,"Air banks are low."),heavy=(ENG,"She is getting heavy, Captain."),aye=(ENG,"Aye, Captain."),
 flooded=(WEP,"Tube flooded. Ready to fire."),away=(WEP,"Torpedo away!"),hit=(WEP,"Direct hit!"),miss=(WEP,"Torpedo missed."),loaded=(WEP,"Tube loaded."),decoy=(WEP,"Decoy away."),hatch=(WEP,"Missile hatches open."),launch=(WEP,"Missile away!"),keys=(WEP,"Two keys, Captain. On your mark."),arm=(WEP,"Tubes are pressurised."),
 tea=(RAD,"Tea for the watch. Thank you, Captain."),home=(RAD,"Harbour control welcomes you home."),radio=(RAD,"Message from fleet command."),impact=(RAD,"Impact confirmed on the test range."))
PET,ZOR,KUZ,GRE,ILY,MAK=(5,1.0,1.07),(10,.98,.93),(5,.95,.88),(6,1.0,.92),(9,1.0,1.09),(10,1.0,1.08)
L.update(
 s_watch1=(XO,"Eleven years she slept, Captain. Some said she would never sail again."),s_watch2=(ENG,"Feel that in the deck? She is breathing."),
 s_trials1=(XO,"Harbour is astern. No lights, no radio, no farewell."),s_trials2=(RAD,"Fleet says good hunting. Then they told us to stop transmitting."),
 s_trench1=(ZOR,"This chart is from nineteen seventy four, Captain. Trust the sonar, not me."),s_trench2=(SON,"Wreck to starboard. A freighter. Nobody came for them."),s_trench3=(XO,"My father mapped this trench. He never said how narrow it was."),
 s_quiet1=(SON,"Two sets of screws above us. They sound bored. Keep them bored."),s_quiet2=(XO,"Nobody moves. Nobody drops a spoon."),
 s_duel1=(SON,"Somebody is out there, Captain. He stops when we stop."),s_duel2=(WEP,"He has heard us. He is coming round."),
 s_ice1=(RAD,"Radio is dead under the pack. We are alone."),s_ice2=(XO,"Listen to it grinding. Like teeth."),
 s_launch1=(WEP,"Range is clear. No ships, no aircraft, only ice."),s_launch2=(XO,"I hope I never hear that order in earnest."),
 s_block1=(RAD,"Fleet says the blockade has orders to sink us."),s_block2=(SON,"That freighter has nineteen people aboard. Please be careful, Captain."),
 s_home1=(ENG,"I can hold the fire or the pumps, Captain. Not both for long."),s_home2=(RAD,"My daughter's school is two streets from that harbour, Captain."),s_home3=(XO,"Harbour light, dead ahead. She made it."),
 c_orlov1=(XO,"Slow and deep, Captain. That is how we get old."),c_orlov2=(XO,"The men trust you. Do not ask me why."),
 c_belov1=(SON,"Go slow and I hear more. At full speed I hear only us."),c_belov2=(SON,"Keep them ahead or abeam. I am deaf astern."),
 c_sidorov1=(ENG,"Treat the reactor gently and she will carry us to the pole."),c_sidorov2=(ENG,"Run at full for long and she gets hot. And loud."),
 c_volkov1=(WEP,"Point the bow at them first. Torpedoes do not turn corners."),c_volkov2=(WEP,"Eighteen fish, six tubes. Make them count."),
 c_lapin1=(RAD,"No messages. That is the best kind of message."),c_zorin1=(ZOR,"The cold layer moves every day. Get beneath it and we vanish."),
 c_kuzmin1=(KUZ,"Borscht at six. Unless somebody shoots at us."),c_greshko1=(GRE,"She answers slowly, Captain. Turn before you need to."),c_dunin1=(MAK,"Trim is good. She wants to dive, this one."),
 c_petrov1=(PET,"I named this one Ludmila. She is my favourite."),c_ilyin1=(ILY,"Green needles, Captain. I like green needles."),c_makarov1=(MAK,"Put your hand on that casing. Warm as a stove."),
 c_mate1=(PET,"All quiet here, Captain."),c_mate2=(ILY,"Careful on the ladder, Captain. It is wet."),c_mate3=(GRE,"Six days until my son's birthday."),
 contact_2=(SON,"Something new out there, Captain."),away_2=(WEP,"Fish is in the water!"),hit_2=(WEP,"That is a hit, Captain!"),aye_2=(ENG,"Yes, Captain."),loaded_2=(WEP,"Fish is loaded."),fixed_2=(ENG,"All secure again, Captain."),flood_2=(ENG,"Water coming in! Get the pumps!"),lost_2=(SON,"Contact is gone."),
 sweep=(SON,"Frigate is turning. She is sweeping the area."),bow=(WEP,"Bring the bow round, Captain. I cannot reach them."),toohot=(ENG,"She is too hot. I am cutting back the power."))
O='/home/claude/typhoongame/www/audio';os.makedirs(O,exist_ok=True);rng=np.random.default_rng(1)
ir=rng.standard_normal(5200)*np.exp(-np.arange(5200)/900.);ir[0]=14
for k,(c,tx) in L.items():
    s,v=c[:2];pt=c[2] if len(c)>2 else 1
    if os.path.exists(f'{O}/{k}.mp3') and pt==1:continue
    a=t.generate(tx,sid=s,speed=v);x=np.array(a.samples,np.float32);sr=a.sample_rate
    x=np.interp(np.arange(0,len(x),pt),np.arange(len(x)),x).astype(np.float32);n=np.where(np.abs(x)>.01)[0];x=x[max(0,n[0]-400):n[-1]+2500]
    x=sosfilt(butter(2,[190,5200],'band',fs=sr,output='sos'),x);x=np.tanh(x/np.abs(x).max()*2.4);x=fftconvolve(x,ir/14)[:len(x)+3500];x=x/np.abs(x).max()*.86
    sf.write('/tmp/v.wav',x.astype(np.float32),sr);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.wav','-ac','1','-ar','24000','-b:a','40k',f'{O}/{k}.mp3'],check=True)
import json;json.dump({k:v[1] for k,v in L.items()},open(O+'/lines.json','w'))
print(len(L))
