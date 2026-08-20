import { Body, Controller, Post } from '@nestjs/common';
import { ApiOperation, ApiResponse, ApiTags } from '@nestjs/swagger';
import { AiService } from './ai.service';
import { AskQuestionDto, IngestDocumentDto } from './dto/ai.dto';

@ApiTags('AI Operations')
@Controller('ai')
export class AiController {
  constructor(private readonly aiService: AiService) {}

  @Post('ingest')
  @ApiOperation({
    summary:
      'Save document in database and send to AI service for vectorization',
  })
  @ApiResponse({
    status: 201,
    description: 'Document successfully saved and processed.',
  })
  async ingestDocument(@Body() body: IngestDocumentDto) {
    return this.aiService.ingestDocument(body.content, body.title);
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
