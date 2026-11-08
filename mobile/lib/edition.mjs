// One source for two separately built mobile editions; keep existing namespaces to preserve user data.
export const DIRECTION=process.env.NEXT_PUBLIC_81858_DIRECTION==='P'?'P':'B';
export const BRAND=DIRECTION==='P'?'只打闲81858':'只打庄81858';
export const NAME=DIRECTION==='P'?'只打闲81858手机版-B12':'只打庄81858手机版-37';
export const NAMESPACE=DIRECTION==='P'?'modification18-P':'modification18-B';
