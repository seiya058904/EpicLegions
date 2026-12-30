extends SceneTree
## A/B trials with equal ranks and a fixed economy. Each seed uses the same timed taps.
const B=preload("res://game/battle.gd")
const R=preload("res://game/roster.gd")
const PLANS={
	"shield":"0101",
	"first":"01031501430121",
	"pole":"6703164061",
	"sky":"01808721",
	"new":"676896A76B",
	"merge":"016780193A16B1",
	"siege":"0619061",
	"thaw":"067301",
	"forest":"A106A31",
	"sun":"016B701",
	"tide":"CDEFCGCH",
	"pearl":"01HC10E1",
	"shell":"1C131C01",
	"powder":"01D01DC1",
	"harp":"01E0311",
	"snare":"6F106F1",
	"bell":"01G01CG1",
	"harbor":"CDCECGCFCH",
	"song":"CECDCGCDE",
	"reef":"CGDCECDH",
	"brass":"CFCDCFCG",
	"current":"C0DC1F1CE1G",
	"levy":"C1F01HC",
	"cannon":"0H010C1",
	"anchor":"01F010F",
	"amber":"IJIJKILIMN",
	"scarab":"I101I101",
	"moon":"0J0J10J",
	"drill":"0K01K0",
	"hive":"0L10L1",
	"time":"0M101M",
	"lion":"010N01",
	"oasis":"IJI1M0N0KJ",
	"pollen":"ILJILM",
	"desert":"IJIJIK",
	"prism":"CM13GIM10",
	"amberguard":"IJI11",
	"wings":"01080N1",
	"glow":"ILIJIIKILMJN",
	"oath":"I1IJ01N10",
	"mirror":"0101M01",
	"mason":"0101K01",
	"twofox":"0101J01",
	"scepter":"0101L01",
	"scorpion":"I1IJKI1",
	"gilt":"ILIJIL",
	"oath1":"0101I01",
	"control":"0101101",
	"control2":"0101301",
	"control3":"0101901",
	"grove":"OPOQOROSOT",
	"pond":"O1O31O",
	"night":"0P1P0P1",
	"needle":"0101Q01",
	"gust":"0101R01",
	"festival":"0101S01",
	"tree":"010T01",
	"maple":"OQOP1SO",
	"brook":"OPQORO",
	"shade":"0JPOQ1",
	"grovetwo":"OPOQOROST",
	"leaf":"0Q01Q0",
	"shards":"O1S0O1R",
	"copse":"OQOPSOQROT",
	"wind":"OQOROQ",
	"twig":"OQOQ",
	"lily":"OQOSOQ",
	"toad":"O1O1",
	"heart":"OP1O10P",
	"seedling":"O1QTO1Q",
	"bark":"OQOQOT",
	"breeze":"OPOQOROS",
	"thicket":"010101T0101",
	"trunk":"01010150101",
	"ever":"01010T101",
	"wood":"OQOSOQOT",
	"camp":"O1O1PO1T",
	"camp2":"O1O10O1T",
	"meadow":"OPOQORSOQOT",
	"recipe":"OPOQOSOQOROT",
	"marsh":"OPOQSS",
	"pond2":"OQOQPOQ",
	"twig2":"OQOQOQ",
	"vine":"1OQ1OQ",
	"leaf2":"0Q01Q010",
	"rail":"UVUWUXUYUZ",
	"driver":"U1U1",
	"courier":"0101V01",
	"looking":"0101W01",
	"welding":"0101X01",
	"lens":"0101Y01",
	"piston":"010Z01",
	"depot":"UVUWUXUY",
	"mail":"UVUVUV",
	"switch":"U1Y0U1W",
	"repair":"UWX1X1",
	"link":"UWU3UW1",
	"watch":"U1V1U1Y1",
	"freight":"UOUZOU",
	"tunnel":"U1K01KU",
	"starlight":"U1YUVUQOUZ",
	"straight":"U1U3U1U9",
	"mechanic":"U1UXU1UY",
	"starrail":"UVU1UYUXUWUZ",
	"boiler":"01010Z0101",
	"locomotive":"U1U1UZU1",
	"engineer":"UVUWU1UXU1UZ",
	"tusk":"01U1Z0UV1",
	"package":"0VUV01VU",
	"voyager":"U1U1XU1WUZ",
	"carriage":"0101050101",
	"platform":"01010H0101",
	"express":"01010N0101",
	"canopy":"01010T0101",
	"crown":"01010B0101",
	"court":"abacadaeaf",
	"royal":"a1a1",
	"drift":"0b01b01",
	"joust":"01c01c",
	"silk":"01d0101",
	"sails":"01e0101",
	"rise":"01010f0101",
	"honor":"0101a01",
	"chill":"0b3a1b",
	"marchers":"abcabd",
	"brave":"a1a3a1af",
	"millers":"a1be01ea",
	"heartfire":"a1dabcf",
	"fleece":"cdac1ab",
	"standard":"0a1bade",
	"weave":"d0a10e1f",
	"flare":"01b1f01",
	"sleet":"bababa",
	"guardpost":"acacac",
	"rescue":"adadad",
	"crank":"aeaeae",
	"ashes":"afafaf",
	"sturdy":"a0af",
	"escort":"a10af",
	"flightline":"a1af",
	"aegis":"aa1af",
	"lantern":"0a1f",
	"clonebig":"a5a5",
	"clonepost":"aZaZ",
	"cloneward":"aTaT",
	"clonebow":"a1a5",
	"postbird":"0a1Z",
	"firewing":"0101f",
	"rebirth":"aa0f",
	"inferno":"b0af10",
	"plume":"0a1a1f",
	"soar":"a1a1f",
	"duet":"0f0f",
	"dragonfly":"aBaB",
	"titan":"0505",
	"dragonpulse":"0101B",
	"horde":"01015",
	"ember":"0a1B",
	"storm":"0a15",
	"reed":"a1d1a1e",
	"skyrail":"U1a1cVbe",
	"blizzard":"b0b0b1",
	"parade":"ghgigjgkgl",
	"bamboo":"g1g1",
	"porcelain":"0h010h1",
	"spinning":"i1i1",
	"paper":"01j0101",
	"fishing":"01k0101",
	"fireworks":"01010l0101",
	"street":"ghgi",
	"farce":"ghgjgk",
	"circus":"ghijgkl",
	"cup":"ghghgh",
	"tumbler":"gigigi",
	"shadeplay":"gjgjgj",
	"floating":"gkgkgk",
	"dance":"glglgl",
	"troupe":"ghi1gl",
	"gusty":"0i01i01",
	"hollow":"0101g01",
	"chime":"0101h01",
	"lotus":"0101k01",
	"rake":"0101j01",
	"nightfall":"0a1a1l",
	"mixedbag":"Ujg1Qkl",
	"cadence":"g1h1k1",
	"pavilion":"gkil1j",
	"signal":"a1ghjkl",
	"party":"iOQ1kl",
	"company":"g1h1jl",
	"chase":"lglg",
	"solo":"l",
}
var errors:=0
var trace:=false
func new_battle():
	return B.new()

func run_trial(stage: int,tier: int,ranks: Array,seq: String,n: int) -> Array:
	var b=new_battle()
	b.setup(stage,ranks,tier,n)
	b.unlocked=R.COUNT
	var k:=0
	var max_ever:=0
	var bought:=0
	var report:={}
	for tick in 14400:
		if tick%18==0:
			var id:=R.CODES.find(seq[k%seq.length()])
			if b.summon(id):
				k+=1
				bought+=R.COST[id]
		b.step(1.0/60)
		if trace:
			for u in b.units:
				if u.side<0: continue
				if u.id not in report: report[u.id]=[R.NAMES[u.kind],snappedf(b.elapsed,.01),0.,0,0]
				if u.hp>0:
					report[u.id][2]=snappedf(b.elapsed-report[u.id][1],.01)
					report[u.id][3]=u.swings
					report[u.id][4]=roundi(u.x)
		max_ever=maxi(max_ever,b.units.size())
		b.events.clear()
		if b.result!=0: break
	if b.result==0:
		errors+=1
		print("Timeout ",seq," seed=",n," rank=",ranks[0]," gates=",b.castle_hp)
	if trace:
		var joined:={}
		for entry in report.values():
			if entry[0] not in joined: joined[entry[0]]=[0,0.,0,0,0]
			var row=joined[entry[0]]
			row[0]+=1
			row[1]+=entry[2]
			row[2]+=entry[3]
			row[3]+=entry[4]
			if entry[3]==0: row[4]+=1
		for key in joined:
			var r=joined[key]
			print("  %s x%d life%.1fs swings%.2f reach%.1f no_hits%d"%[key,r[0],r[1]/r[0],float(r[2])/r[0],float(r[3])/r[0],r[4]])
	return [int(b.result==1),b.elapsed,b.kills,roundi(100.0*b.castle_hp[0]/b.castle_max[0]),
		roundi(100.0*b.castle_hp[1]/b.castle_max[1]),k,bought,max_ever]

func _initialize():
	var args:=OS.get_cmdline_user_args()
	trace=args.has("trace")
	var samples:=int(args[0]) if args.size()>0 else 6
	var stage:=int(args[1])-1 if args.size()>1 else 7
	var tier:=int(args[2]) if args.size()>2 else 0
	var tiers:=[1,2,3,4] if args.size()<=3 else [int(args[3])]
	var total:=0
	for rank in tiers:
		var levels:=R.ranks([])
		levels.fill(rank)
		for mode in PLANS:
			if args.size()>(5 if trace else 4) and mode not in args: continue
			var sums:=[0,0.0,0,0,0,0,0,0]
			for i in samples:
				var outcome:=run_trial(stage,tier,levels,PLANS[mode],i+1)
				for j in outcome.size(): sums[j]+=outcome[j]
				total+=1
			for j in range(1,sums.size()): sums[j]=float(sums[j])/samples
			print("T%d S%d L%d %-8s %d/%d time%.1f kills%.1f hp%.0f vs%.0f taps%.1f paid%.0f peak%.1f"%[
				tier,stage+1,rank,mode,sums[0],samples,sums[1],sums[2],sums[3],sums[4],sums[5],sums[6],sums[7]])
	if total==0:
		push_error("No trial sequences matched")
		errors+=1
	print("Trials count=",total," timeouts=",errors)
	quit(int(errors>0))
