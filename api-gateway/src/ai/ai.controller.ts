import { Body, Controller, Post } from '@nestjs/common';
import { ApiOperation, ApiResponse, ApiTags } from '@nestjs/swagger';
import { AiService } from './ai.service';
import { AskQuestionDto, IngestDocumentDto } from './dto/ai.dto';

@ApiTags('AI Operations') // Category in Swagger
@Controller('ai')
export class AiController {
  constructor(private readonly aiService: AiService) {}

  @Post('ingest')
  @ApiOperation({ summary: 'Ingest and vectorize a text chunk' })
  @ApiResponse({
    status: 201,
    description: 'Text successfully processed and stored.',
  })
  async ingestDocument(@Body() body: IngestDocumentDto) {
    return this.aiService.ingestDocument(body.documentId, body.content);
  }

  @Post('ask')
  @ApiOperation({
    summary: 'Ask the AI a question based on the private database',
  })
  @ApiResponse({ status: 201, description: 'Answer successfully generated.' })
  async askQuestion(@Body() body: AskQuestionDto) {
    return this.aiService.askQuestion(body.query, body.limit || 3);
  }
}
