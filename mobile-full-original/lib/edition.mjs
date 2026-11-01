/** Build with NEXT_PUBLIC_81858_BET_DIRECTION=B or P.
 * The B edition retains original account namespace for backwards compatibility.
 * P must be deployed as a distinct app/site and uses separate storage and cloud owner.
 */
export const BET_DIRECTION=process.env.NEXT_PUBLIC_81858_BET_DIRECTION==='P'?'P':'B';
export const BRAND=BET_DIRECTION==='B'?'只打庄81858':'只打闲81858';
export const STORAGE_DB=BET_DIRECTION==='B'?'zhidazhuang-81858-mobile':'zhidazhuang-81858-mobile-P25';
export const ACTIVE_KEY=BET_DIRECTION==='B'?'81858-active':'81858-P25-active';
export const DEVICE_KEY=BET_DIRECTION==='B'?'81858-device':'81858-P25-device';
export const ownerOf=userId=>BET_DIRECTION==='B'?userId:userId+':81858-P25';
