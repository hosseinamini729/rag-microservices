import { Body, Controller, Post } from '@nestjs/common';
import { AiService } from './ai.service';

@Controller('ai')
export class AiController {
  constructor(private readonly aiService: AiService) {}

  @Post('ingest')
  async ingestDocument(@Body() body: { documentId: number; content: string }) {
    return this.aiService.ingestDocument(body.documentId, body.content);
  }

  @Post('ask')
  async askQuestion(@Body() body: { query: string; limit?: number }) {
    return this.aiService.askQuestion(body.query, body.limit || 3);
  }
}
