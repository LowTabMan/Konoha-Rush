const paths: Record<string,string>={
 compare:'M3 5h7v14H3zM14 5h7v14h-7zM14 16l2-4 2 3 3-5',
 mountain:'M3 4h18v16H3zM3 15l4-4 4 4 5-6 5 6M8 8h.1',
 flag:'M5 21V4C10 0 15 8 21 4V15C15 19 10 11 5 15',
 down:'m6 9 6 6 6-6',right:'m9 6 6 6-6 6',back:'m15 6-6 6 6 6',close:'M5 5l14 14M5 19 19 5',
 next:'M5 5l10 7-10 7zM19 5v14',play:'M6 4v16l13-8z',pause:'M6 4h4v16H6zM14 4h4v16h-4z',
 replay:'M3 11a9 9 0 1 1 3 8M3 4v7h7', expand:'M9 4H4v5m11-5h5v5M4 15v5h5m6 0h5v-5',
 help:'M22 12a10 10 0 1 1-20 0a10 10 0 0 1 20 0M9 9a3 3 0 1 1 5 2l-2 2v1m0 3h.01',
 users:'M14 8a4 4 0 1 1-8 0a4 4 0 1 1 8 0M2 21a7 6 0 0 1 15 0M17 4q6 4 0 8m1 3q4 1 4 6',
 film:'M3 6h18v13H3zM10 10l5 2.5L10 15z',camera:'M3 6h12v12H3zM15 10l6-3v10l-6-3',
 tree:'M3 4h5v7H3m0 2h5v7H3m5-13h6v10H8m6-5h7',
 check:'m4 12 5 5L20 6',search:'M18 10a7.5 7.5 0 1 1-15 0a7.5 7.5 0 1 1 15 0m-2 6 5 5',
 bolt:'m14 2-11 12h8l-1 8 11-13h-8z',forward:'M3 5v14l9-7zm9 0v14l9-7z',
 shuffle:'M3 6h3c6 0 6 12 12 12h3m-3-3 3 3-3 3M3 18h3q2 0 4-3m4-6q1-3 4-3h3m-3-3 3 3-3 3',
 focus:'M4 8V4h4m8 0h4v4M4 16v4h4m8 0h4v-4M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
 zoom:'M18 10a7.5 7.5 0 1 1-15 0a7.5 7.5 0 1 1 15 0m-2 6 5 5M7 10h7m-3.5-3.5v7',
 orbit:'M12 7c-6 0-10 2-10 5s4 5 10 5 10-2 10-5q0-2-4-3m-4 5-3 3 3 3M12 3v8',
 cup:'M7 4h10v6a5 5 0 0 1-10 0zM7 6H3q0 7 6 7m8-7h4q0 7-6 7m-3 2v5m-5 1h10'
}
export function icon(name:string){
  return `<svg aria-hidden="true" viewBox="0 0 24 24" fill="${['play','pause','bolt'].includes(name)?'currentColor':'none'}" stroke="currentColor" stroke-width="${name==='pause'?0:1.9}" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[name]}"/></svg>`
}
