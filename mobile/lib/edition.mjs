/** Build twice with NEXT_PUBLIC_81858_BET_DIRECTION=B or P.
 * Keep existing B/P namespaces to preserve each edition's saved books;
 * the same source tree produces separate URLs and independent cloud owners.
 */
export const DIRECTION=process.env.NEXT_PUBLIC_81858_BET_DIRECTION==='P'?'P':'B';
export const BRAND=DIRECTION==='P'?'只打闲81858':'只打庄81858';
export const NAME=DIRECTION==='P'?'只打闲81858手机版-B5':'只打庄81858手机版-30';
export const NAMESPACE='modification18-'+DIRECTION;
export const ACTIVE_KEY='81858-'+NAMESPACE+'-active';
export const DEVICE_KEY='81858-'+NAMESPACE+'-device';

