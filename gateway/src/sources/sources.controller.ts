import {
  Body,
  Controller,
  Get,
  Param,
  ParseIntPipe,
  Post,
  Req,
  UseGuards,
} from '@nestjs/common';
import { ApiKeyGuard } from '../auth/api-key.guard';
import { CreateSourceDto } from './dto/create-source.dto';
import { SourcesService } from './sources.service';

@Controller('sources')
@UseGuards(ApiKeyGuard)
export class SourcesController {
  constructor(private readonly sourcesService: SourcesService) {}

  @Post()
  create(@Body() dto: CreateSourceDto, @Req() req: any) {
    return this.sourcesService.create(dto, req.user);
  }

  @Get()
  findAll(@Req() req: any) {
    return this.sourcesService.findAllForUser(req.user);
  }

  @Get(':id/context')
  getContext(@Param('id', ParseIntPipe) id: number, @Req() req: any) {
    return this.sourcesService.getContext(id, req.user);
  }
}
