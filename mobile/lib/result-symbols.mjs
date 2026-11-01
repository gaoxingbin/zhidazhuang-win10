/** Preserve canonical raw B=Banker, P=Player in storage/imports. Player UI swaps labels. */
export function actualResult(symbol,direction='B'){
  if(direction==='P'&&(symbol==='B'||symbol==='P'))return symbol==='B'?'P':'B';
  return symbol;
}
export const visibleResult=actualResult;
export function resultDescription(direction){return direction==='P'?'B＝闲赢，P＝庄输；闲赢不扣5%':'B＝庄赢，P＝闲输；庄赢净入95%';}
