import { Module } from '@nestjs/common';
import { ConfigModule } from '@nestjs/config';
import { AiModule } from './ai/ai.module';

@Module({
  imports: [
    ConfigModule.forRoot({
      isGlobal: true, // فعال‌سازی در کل پروژه
    }),
    AiModule,
  ],
})
export class AppModule {}
