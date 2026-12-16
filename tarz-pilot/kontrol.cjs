const read=p=>JSON.parse(require('fs').readFileSync(p,'utf8'));
for(const name of ['saray','kisiler','savaslar']){
 const rows=read('osmanli/konular/'+name+'.json').slice(-10);
 console.log(name,'son açılışlarda Ama sence tekrarları',rows.filter(x=>/ama sence/i.test(x.kanca)).length,'/',rows.length);
}
