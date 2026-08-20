// Add the Get decorator to the imports
import { Body, Controller, Get, Post } from '@nestjs/common';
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

  // Add a new endpoint to get the list of documents
  @Get('documents')
  @ApiOperation({ summary: 'Retrieve the list of all stored documents' })
  @ApiResponse({
    status: 200,
    description: 'Document list successfully retrieved.',
  })
  async getAllDocuments() {
    return this.aiService.getAllDocuments();
  }
}
