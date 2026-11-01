import { sqliteTable,text,integer,primaryKey,index,uniqueIndex } from 'drizzle-orm/sqlite-core';
export const books=sqliteTable('cloud_books',{
 id:text('id').primaryKey(),owner:text('owner').notNull(),device:text('device').notNull(),name:text('name').notNull(),seq:integer('seq').notNull().default(0),head:text('head').notNull(),created:text('created').notNull(),updated:text('updated').notNull(),
},t=>[index('cloud_books_owner').on(t.owner)]);
export const chunks=sqliteTable('cloud_chunks',{
 book:text('book').notNull().references(()=>books.id),start:integer('start_seq').notNull(),end:integer('end_seq').notNull(),data:text('data').notNull(),digest:text('digest').notNull(),created:text('created').notNull(),
},t=>[primaryKey({columns:[t.book,t.start]})]);

export const syncAccounts=sqliteTable('sync_accounts',{
 owner:text('owner').primaryKey(),activeBook:text('active_book').notNull(),updated:text('updated').notNull(),
});
export const syncBooks=sqliteTable('sync_books',{
 id:text('id').primaryKey(),owner:text('owner').notNull(),name:text('name').notNull(),baseBook:text('base_book').notNull(),baseSeq:integer('base_seq').notNull(),baseHead:text('base_head').notNull(),seq:integer('seq').notNull(),head:text('head').notNull(),created:text('created').notNull(),updated:text('updated').notNull(),
},t=>[index('sync_books_owner').on(t.owner)]);
export const syncEvents=sqliteTable('sync_events',{
 book:text('book').notNull().references(()=>syncBooks.id),seq:integer('seq').notNull(),eventId:text('event_id').notNull(),data:text('data').notNull(),
},t=>[primaryKey({columns:[t.book,t.seq]}),uniqueIndex('sync_events_id').on(t.book,t.eventId)]);
